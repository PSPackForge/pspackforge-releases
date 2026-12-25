#!/usr/bin/env python3
"""
3-Tier Mirror Advisory Sync & Triage Engine for PSPackForge/pspackforge-releases.

Features:
- Parses both GitHub YAML Issue Forms and Markdown fallback bodies.
- Sanitizes and normalizes mirror URLs identically to PSPackForge's frontend.
- Probes safe allowlisted direct hosts (HEAD / Range GET) on new issues & hourly
  re-checks, applying/removing `verified-dead` only on objective 404/410 proof.
- Enforces anti-Sybil account-age filtering (>= 30 days) across unique authors
  and 👍 (+1) reactions.
- Publishes graduated `warn` / `hide` advisories to `data/mirror-advisories.json`
  via the GitHub Contents API only when entries actually change.
"""

from __future__ import annotations

import argparse
import base64
import ipaddress
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

ADVISORY_PATH = "data/mirror-advisories.json"
MIN_ACCOUNT_AGE_DAYS = 30
PROBE_MARKER = "<!-- pspf-probe -->"
DUP_REPORTER_RE = re.compile(r"<!--\s*pspf-dup-reporter:\s*([A-Za-z0-9-]+)\s*-->")
DUP_ISSUE_RE_TEMPLATE = "<!-- pspf-dup-issue: {issue_number} -->"

STRIP_EXACT_QUERY_PARAMS = frozenset(
    {
        "token",
        "sig",
        "signature",
        "auth",
        "expires",
        "exp",
        "key",
        "apikey",
        "api_key",
        "session",
        "cookie",
        "access_token",
        "pass",
        "password",
        "fbclid",
        "gclid",
        "ref",
    }
)
STRIP_PREFIX_QUERY_PARAMS = ("x-amz-", "utm_")

REASON_LABEL_TO_ID = {
    "dead / removed": "dead",
    "ad redirect / fake buttons": "ad_redirect",
    "wrong or fake file": "wrong_file",
    "login / region blocked": "access_blocked",
}

SAFE_PROBE_EXACT_HOSTS = frozenset(
    {
        "archive.org",
        "github.com",
        "objects.githubusercontent.com",
        "raw.githubusercontent.com",
        "release-assets.githubusercontent.com",
        "pixeldrain.com",
        "vikingfile.com",
    }
)
SAFE_PROBE_SUFFIX_HOSTS = (".archive.org",)


def scrub_sensitive_text(value: str) -> str:
    return re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "<lan-ip>", value).strip()


def _should_strip_query_param(name: str) -> bool:
    lower = name.strip().lower()
    if lower in STRIP_EXACT_QUERY_PARAMS:
        return True
    return any(lower.startswith(prefix) for prefix in STRIP_PREFIX_QUERY_PARAMS)


def sanitize_mirror_url(raw_url: str) -> str:
    trimmed = raw_url.strip()
    if not trimmed:
        return ""
    try:
        parsed = urllib.parse.urlsplit(trimmed)
        if not parsed.scheme or not parsed.netloc:
            return scrub_sensitive_text(trimmed.split("#", 1)[0])

        scheme = parsed.scheme.lower()
        hostname = (parsed.hostname or "").lower()
        port = parsed.port
        if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
            netloc = hostname
        elif port is not None:
            netloc = f"{hostname}:{port}"
        else:
            netloc = hostname

        kept_params: list[tuple[str, str]] = []
        for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True):
            if not _should_strip_query_param(k):
                kept_params.append((k, v))

        query = urllib.parse.urlencode(kept_params)
        path = parsed.path or "/"
        if len(path) > 1:
            path = path.rstrip("/") or "/"

        rebuilt = urllib.parse.urlunsplit((scheme, netloc, path, query, ""))
        return scrub_sensitive_text(rebuilt)
    except Exception:
        return scrub_sensitive_text(trimmed.split("#", 1)[0])


def normalize_mirror_flag_key(raw_url: str) -> str:
    sanitized = sanitize_mirror_url(raw_url)
    if not sanitized:
        return ""
    try:
        parsed = urllib.parse.urlsplit(sanitized)
        scheme = "https" if parsed.scheme == "http" else parsed.scheme.lower()
        hostname = (parsed.hostname or "").lower()
        port = parsed.port
        netloc = f"{hostname}:{port}" if port is not None else hostname
        params = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
        params.sort(key=lambda pair: (pair[0], pair[1]))
        query = urllib.parse.urlencode(params)
        return urllib.parse.urlunsplit((scheme, netloc, parsed.path, query, ""))
    except Exception:
        return sanitized.lower()


def normalize_reason_id(raw_reason: str | None) -> str:
    if not raw_reason:
        return "dead"
    lower = raw_reason.strip().lower()
    if lower in REASON_LABEL_TO_ID:
        return REASON_LABEL_TO_ID[lower]
    if any(tok in lower for tok in ("ad redirect", "fake button", "redirect", "popup", "ads")):
        return "ad_redirect"
    if any(tok in lower for tok in ("wrong", "fake file", "corrupt", "mismatch", "malware")):
        return "wrong_file"
    if any(tok in lower for tok in ("login", "region", "paywall", "blocked", "auth", "401", "403")):
        return "access_blocked"
    return "dead"


def parse_dead_link_issue_body(body: str | None) -> dict[str, str]:
    """Extract structured dead-link fields from YAML Issue Form or Markdown body."""
    if not body:
        return {}

    fields: dict[str, str] = {}

    # 1. YAML Issue Form sections: "### Heading\n\nValue"
    section_pattern = re.compile(r"^###\s+(.+?)\s*\n(.*?)(?=^###\s+|\Z)", re.M | re.S)
    for match in section_pattern.finditer(body):
        heading = match.group(1).strip().lower()
        val = match.group(2).strip()
        if not val or val == "_No response_":
            continue
        if heading == "title id":
            fields["titleId"] = val
        elif heading == "mirror provider":
            fields["provider"] = val
        elif heading == "sanitized mirror url":
            fields["url"] = val.strip("`").strip()
        elif heading == "issue type":
            fields["reason"] = val
        elif heading.startswith("additional notes"):
            fields["notes"] = val

    # 2. Markdown fallback bullets: "- **Key:** `value`" or "- **Key:** value"
    bullet_pattern = re.compile(r"^- \*\*(.+?):\*\*\s*(.+)$", re.M)
    for match in bullet_pattern.finditer(body):
        key = match.group(1).strip().lower()
        val = match.group(2).strip().strip("`").strip()
        if not val or val == "_No response_":
            continue
        if key == "sanitized mirror url" and "url" not in fields:
            fields["url"] = val
        elif key == "mirror provider" or (key == "provider" and "provider" not in fields):
            fields["provider"] = val
        elif key == "issue type" and "reason" not in fields:
            fields["reason"] = val
        elif key == "title" and "titleId" not in fields:
            tid_match = re.search(r"\b((?:PPSA|CUSA)\d{5})\b", val, re.I)
            if tid_match:
                fields["titleId"] = tid_match.group(1).upper()

    # Fallback URL scan if formatted slightly differently
    if "url" not in fields:
        url_match = re.search(r"https?://[^\s)`\"'<>]+", body)
        if url_match:
            fields["url"] = url_match.group(0)

    return fields


def is_safe_probe_url(raw_url: str) -> bool:
    try:
        parsed = urllib.parse.urlsplit(raw_url.strip())
    except Exception:
        return False
    if parsed.scheme.lower() not in ("http", "https"):
        return False
    host = (parsed.hostname or "").lower()
    if not host or host == "localhost":
        return False
    try:
        ipaddress.ip_address(host)
        return False
    except ValueError:
        pass
    if host in SAFE_PROBE_EXACT_HOSTS:
        return True
    return any(host.endswith(suffix) for suffix in SAFE_PROBE_SUFFIX_HOSTS)


def probe_direct_mirror(raw_url: str, timeout_s: int = 10) -> tuple[str, int | None, str]:
    """
    Probe allowlisted direct-download hosts safely.
    Returns (classification, http_status, summary) where classification is one of:
    'hard_dead' | 'auth_or_restricted' | 'alive' | 'inconclusive'.
    """
    sanitized = sanitize_mirror_url(raw_url)
    if not is_safe_probe_url(sanitized):
        return ("inconclusive", None, "Host is outside direct-probe allowlist; awaiting community or maintainer verification.")

    class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> Any:
            if not is_safe_probe_url(newurl):
                raise urllib.error.HTTPError(newurl, code, "Redirect to unallowlisted host blocked", headers, fp)
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    opener = urllib.request.build_opener(_SafeRedirectHandler())
    headers = {"User-Agent": "PSPackForge-MirrorCheck/1.0"}

    for method, extra_headers in (("HEAD", {}), ("GET", {"Range": "bytes=0-0"})):
        req = urllib.request.Request(sanitized, method=method, headers={**headers, **extra_headers})
        try:
            with opener.open(req, timeout=timeout_s) as resp:
                code = getattr(resp, "status", 200)
                if 200 <= code < 300:
                    return ("alive", code, f"Direct probe returned HTTP {code} (link appears active).")
                return ("inconclusive", code, f"Direct probe returned HTTP {code}.")
        except urllib.error.HTTPError as exc:
            code = exc.code
            if code == 405 and method == "HEAD":
                continue
            if code in (404, 410):
                return ("hard_dead", code, f"Direct probe confirmed HTTP {code} (removed / not found).")
            if code in (401, 403):
                return ("auth_or_restricted", code, f"Direct probe returned HTTP {code} (login-gated or rate-limited; not auto-confirmed).")
            return ("inconclusive", code, f"Direct probe returned HTTP {code}.")
        except Exception as exc:
            return ("inconclusive", None, f"Direct probe inconclusive ({exc}).")

    return ("inconclusive", None, "Direct probe inconclusive.")


def parse_iso_datetime(raw: str | None) -> datetime | None:
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def is_eligible_user(
    login: str,
    user_created_at: str | None,
    now: datetime,
    min_age_days: int = MIN_ACCOUNT_AGE_DAYS,
) -> bool:
    if not login or login.endswith("[bot]"):
        return False
    created = parse_iso_datetime(user_created_at)
    if created is None:
        return False
    age_days = (now - created).total_seconds() / 86400.0
    return age_days >= min_age_days


def extract_merged_reporters_from_comments(comments: list[dict[str, Any]]) -> list[str]:
    logins: list[str] = []
    for comment in comments:
        body = comment.get("body") or ""
        for match in DUP_REPORTER_RE.finditer(body):
            login = match.group(1).strip()
            if login and not login.endswith("[bot]"):
                logins.append(login)
    return logins


def _select_canonical_item(group: list[dict[str, Any]]) -> dict[str, Any]:
    def _rank(item: dict[str, Any]) -> tuple[int, int]:
        lbls = {l.get("name", "").lower() for l in item["issue"].get("labels", [])}
        priority = (
            0
            if ("hide-mirror" in lbls or "confirmed" in lbls)
            else (1 if "verified-dead" in lbls else 2)
        )
        return (priority, int(item["issue"]["number"]))

    return sorted(group, key=_rank)[0]


def build_open_issues_map(issues: list[dict[str, Any]]) -> dict[str, str]:
    """Map every open non-false-positive dead-link mirror key to its canonical issue URL."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for issue in issues:
        if issue.get("pull_request"):
            continue
        fields = parse_dead_link_issue_body(issue.get("body"))
        key = normalize_mirror_flag_key(fields.get("url", ""))
        if not key:
            continue
        grouped.setdefault(key, []).append({"issue": issue, "fields": fields})

    open_issues: dict[str, str] = {}
    for key in sorted(grouped.keys()):
        group = grouped[key]
        labels_all = {
            lbl.get("name", "").strip().lower()
            for item in group
            for lbl in item["issue"].get("labels", [])
            if lbl.get("name")
        }
        if "false-positive" in labels_all or "keep-active" in labels_all:
            continue
        canonical = _select_canonical_item(group)["issue"]
        html_url = (canonical.get("html_url") or "").strip()
        if html_url.startswith("https://"):
            open_issues[key] = html_url
    return open_issues


def build_advisory_entries(
    issues: list[dict[str, Any]],
    reactions_by_issue: dict[int, list[str]],
    user_created_by_login: dict[str, str | None],
    merged_reporters_by_issue: dict[int, list[str]] | None = None,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    """Aggregate open dead-link issues into graduated warn/hide advisory entries."""
    current_time = now or datetime.now(timezone.utc)
    merged_map = merged_reporters_by_issue or {}
    grouped: dict[str, list[dict[str, Any]]] = {}

    for issue in issues:
        if issue.get("pull_request"):
            continue
        fields = parse_dead_link_issue_body(issue.get("body"))
        raw_url = fields.get("url", "")
        key = normalize_mirror_flag_key(raw_url)
        if not key:
            continue
        grouped.setdefault(key, []).append({"issue": issue, "fields": fields})

    entries: list[dict[str, Any]] = []
    for _key, group in grouped.items():
        labels_all: set[str] = set()
        for item in group:
            for lbl in item["issue"].get("labels", []):
                name = lbl.get("name", "").strip().lower()
                if name:
                    labels_all.add(name)

        if "false-positive" in labels_all or "keep-active" in labels_all:
            continue

        has_confirmed = "confirmed" in labels_all
        has_hide_mirror = "hide-mirror" in labels_all
        has_verified_dead = "verified-dead" in labels_all

        candidate_logins: set[str] = set()
        for item in group:
            issue = item["issue"]
            author = (issue.get("user") or {}).get("login")
            if author:
                candidate_logins.add(author)
            for reactor in reactions_by_issue.get(issue["number"], []):
                candidate_logins.add(reactor)
            for merged in merged_map.get(issue["number"], []):
                candidate_logins.add(merged)

        eligible_count = sum(
            1
            for login in candidate_logins
            if is_eligible_user(login, user_created_by_login.get(login), current_time)
        )

        confirmations = max(eligible_count, 1) if (has_confirmed or has_hide_mirror) else eligible_count

        action: str | None = None
        if has_hide_mirror or (has_verified_dead and confirmations >= 2) or confirmations >= 5:
            action = "hide"
        elif has_confirmed or has_verified_dead or confirmations >= 3:
            action = "warn"

        if action is None:
            continue

        if has_confirmed or has_hide_mirror:
            verified_by = "maintainer"
        elif has_verified_dead:
            verified_by = "probe"
        else:
            verified_by = "community"

        primary = _select_canonical_item(group)
        p_issue = primary["issue"]
        p_fields = primary["fields"]
        note_text = scrub_sensitive_text(p_fields.get("notes", ""))[:200] or None

        entries.append(
            {
                "url": sanitize_mirror_url(p_fields["url"]),
                "titleId": p_fields.get("titleId") or None,
                "provider": p_fields.get("provider") or None,
                "reason": normalize_reason_id(p_fields.get("reason")),
                "note": note_text,
                "confirmations": confirmations,
                "action": action,
                "verifiedBy": verified_by,
                "verifiedAt": (p_issue.get("updated_at") or p_issue.get("created_at") or current_time.isoformat()),
                "issueUrl": p_issue.get("html_url"),
            }
        )

    entries.sort(key=lambda e: (e["url"], e.get("titleId") or ""))
    return entries


class GitHubClient:
    def __init__(self, repo: str, token: str) -> None:
        self.repo = repo
        self.token = token

    def request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> Any:
        url = path if path.startswith("https://") else f"https://api.github.com{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "PSPackForge-MirrorSync/1.0",
        }
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else None

    def list_open_dead_link_issues(self) -> list[dict[str, Any]]:
        issues: list[dict[str, Any]] = []
        page = 1
        while True:
            batch = self.request(
                "GET",
                f"/repos/{self.repo}/issues?state=open&labels=dead-link&per_page=100&page={page}",
            )
            if not batch:
                break
            issues.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        return issues

    def list_plus_one_reactions(self, issue_number: int) -> list[str]:
        logins: list[str] = []
        page = 1
        while True:
            batch = self.request(
                "GET",
                f"/repos/{self.repo}/issues/{issue_number}/reactions?content=%2B1&per_page=100&page={page}",
            )
            if not batch:
                break
            for item in batch:
                login = (item.get("user") or {}).get("login")
                if login:
                    logins.append(login)
            if len(batch) < 100:
                break
            page += 1
        return logins

    def get_user_created_at(self, login: str, cache: dict[str, str | None]) -> str | None:
        if login in cache:
            return cache[login]
        try:
            user = self.request("GET", f"/users/{urllib.parse.quote(login)}")
            cache[login] = user.get("created_at") if isinstance(user, dict) else None
        except urllib.error.HTTPError:
            cache[login] = None
        return cache[login]

    def ensure_label(self, name: str, color: str, description: str) -> None:
        try:
            self.request(
                "POST",
                f"/repos/{self.repo}/labels",
                {"name": name, "color": color, "description": description},
            )
        except urllib.error.HTTPError as exc:
            if exc.code != 422:
                raise

    def add_label(self, issue_number: int, label: str) -> None:
        self.request(
            "POST",
            f"/repos/{self.repo}/issues/{issue_number}/labels",
            {"labels": [label]},
        )

    def remove_label(self, issue_number: int, label: str) -> None:
        try:
            self.request(
                "DELETE",
                f"/repos/{self.repo}/issues/{issue_number}/labels/{urllib.parse.quote(label)}",
            )
        except urllib.error.HTTPError as exc:
            if exc.code != 404:
                raise

    def list_issue_comments(self, issue_number: int) -> list[dict[str, Any]]:
        comments: list[dict[str, Any]] = []
        page = 1
        while True:
            batch = self.request(
                "GET",
                f"/repos/{self.repo}/issues/{issue_number}/comments?per_page=100&page={page}",
            )
            if not batch:
                break
            comments.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        return comments

    def add_comment(self, issue_number: int, body: str) -> None:
        self.request(
            "POST",
            f"/repos/{self.repo}/issues/{issue_number}/comments",
            {"body": body},
        )

    def close_issue_as_duplicate(self, issue_number: int) -> None:
        self.request(
            "PATCH",
            f"/repos/{self.repo}/issues/{issue_number}",
            {"state": "closed", "state_reason": "not_planned"},
        )

    def upsert_probe_comment(self, issue_number: int, message: str) -> None:
        body = f"{PROBE_MARKER}\n{message}"
        comments = self.list_issue_comments(issue_number)
        for c in comments:
            if PROBE_MARKER in (c.get("body") or ""):
                self.request(
                    "PATCH",
                    f"/repos/{self.repo}/issues/comments/{c['id']}",
                    {"body": body},
                )
                return
        self.add_comment(issue_number, body)


def triage_single_issue(gh: GitHubClient, issue_number: int) -> None:
    issue = gh.request("GET", f"/repos/{gh.repo}/issues/{issue_number}")
    labels = {l.get("name", "").lower() for l in issue.get("labels", [])}
    if "dead-link" not in labels:
        return
    fields = parse_dead_link_issue_body(issue.get("body"))
    raw_url = fields.get("url", "")
    if not raw_url:
        return

    key = normalize_mirror_flag_key(raw_url)
    if key:
        older_matches = []
        for other in gh.list_open_dead_link_issues():
            if other.get("pull_request") or other["number"] >= issue_number:
                continue
            other_fields = parse_dead_link_issue_body(other.get("body"))
            if normalize_mirror_flag_key(other_fields.get("url", "")) == key:
                older_matches.append({"issue": other, "fields": other_fields})

        if older_matches:
            canonical = _select_canonical_item(older_matches)["issue"]
            canonical_num = canonical["number"]
            reporter = ((issue.get("user") or {}).get("login") or "").strip()

            gh.ensure_label(
                "duplicate",
                "cfd3d7",
                "This issue or pull request already exists",
            )
            dup_issue_marker = DUP_ISSUE_RE_TEMPLATE.format(issue_number=issue_number)
            canonical_comments = gh.list_issue_comments(canonical_num)
            already_merged = any(
                dup_issue_marker in (c.get("body") or "") for c in canonical_comments
            )
            if not already_merged:
                lines = []
                if reporter and not reporter.endswith("[bot]"):
                    lines.append(f"<!-- pspf-dup-reporter: {reporter} -->")
                lines.append(dup_issue_marker)
                who = f" by @{reporter}" if reporter else ""
                lines.append(
                    f"Additional report merged from #{issue_number}{who} (counted toward confirmation threshold)."
                )
                gh.add_comment(canonical_num, "\n".join(lines))

            gh.add_comment(
                issue_number,
                f"Duplicate of #{canonical_num}. Your report has been merged into #{canonical_num} and counted toward its confirmation threshold — please add a 👍 reaction there if you'd like to follow updates.",
            )
            gh.add_label(issue_number, "duplicate")
            gh.close_issue_as_duplicate(issue_number)
            return

    classification, _code, summary = probe_direct_mirror(raw_url)
    if classification == "hard_dead":
        gh.ensure_label(
            "verified-dead",
            "d93f0b",
            "Automated probe confirmed HTTP 404/410 on direct host",
        )
        gh.add_label(issue_number, "verified-dead")
        gh.upsert_probe_comment(
            issue_number,
            f"**Automated Mirror Probe:** {summary}\n\nApplied `verified-dead`. Community members can add a 👍 reaction to escalate to auto-hide.",
        )
    else:
        gh.upsert_probe_comment(
            issue_number,
            f"**Automated Mirror Probe:** {summary}\n\nCommunity members can confirm this report with a 👍 reaction (`3+` eligible accounts warn, `5+` auto-hide).",
        )


def recheck_verified_dead_issues(gh: GitHubClient, issues: list[dict[str, Any]]) -> None:
    for issue in issues:
        labels = {l.get("name", "").lower() for l in issue.get("labels", [])}
        if "verified-dead" not in labels:
            continue
        fields = parse_dead_link_issue_body(issue.get("body"))
        raw_url = fields.get("url", "")
        if not raw_url:
            continue
        classification, _code, summary = probe_direct_mirror(raw_url)
        if classification == "alive":
            gh.remove_label(issue["number"], "verified-dead")
            gh.upsert_probe_comment(
                issue["number"],
                f"**Automated Mirror Probe (Recovery):** {summary}\n\nRemoved `verified-dead`.",
            )


def publish_if_changed(
    gh: GitHubClient,
    entries: list[dict[str, Any]],
    open_issues: dict[str, str],
    publish: bool,
) -> bool:
    current_sha: str | None = None
    existing_entries: list[dict[str, Any]] = []
    existing_open_issues: dict[str, str] = {}
    try:
        file_obj = gh.request("GET", f"/repos/{gh.repo}/contents/{ADVISORY_PATH}")
        current_sha = file_obj.get("sha")
        decoded = base64.b64decode(file_obj.get("content", "")).decode("utf-8")
        parsed_existing = json.loads(decoded)
        existing_entries = parsed_existing.get("entries", [])
        existing_open_issues = parsed_existing.get("openIssues", {})
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise

    if existing_entries == entries and existing_open_issues == open_issues:
        print(
            f"No advisory changes ({len(entries)} entries, {len(open_issues)} open issues) — skipping commit."
        )
        return False

    payload_doc = {
        "schemaVersion": 1,
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "openIssues": open_issues,
        "entries": entries,
    }
    encoded_content = base64.b64encode(
        (json.dumps(payload_doc, indent=2) + "\n").encode("utf-8")
    ).decode("ascii")

    if not publish:
        print(f"[dry-run] Would update {ADVISORY_PATH} with {len(entries)} entries.")
        return True

    body: dict[str, Any] = {
        "message": f"chore(advisories): sync {len(entries)} mirror advisories",
        "content": encoded_content,
    }
    if current_sha:
        body["sha"] = current_sha

    gh.request("PUT", f"/repos/{gh.repo}/contents/{ADVISORY_PATH}", body)
    print(f"Updated {ADVISORY_PATH} ({len(entries)} entries).")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync PSPackForge mirror advisories")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "PSPackForge/pspackforge-releases"))
    parser.add_argument("--triage-issue", type=int, default=None)
    parser.add_argument("--recheck-verified-dead", action="store_true")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("GITHUB_TOKEN is required", file=sys.stderr)
        return 1

    gh = GitHubClient(args.repo, token)

    if args.triage_issue is not None:
        triage_single_issue(gh, args.triage_issue)

    issues = gh.list_open_dead_link_issues()
    if args.recheck_verified_dead:
        recheck_verified_dead_issues(gh, issues)
        issues = gh.list_open_dead_link_issues()

    reactions_by_issue: dict[int, list[str]] = {}
    merged_reporters_by_issue: dict[int, list[str]] = {}
    user_cache: dict[str, str | None] = {}
    for issue in issues:
        num = issue["number"]
        reactors = gh.list_plus_one_reactions(num)
        reactions_by_issue[num] = reactors
        merged = extract_merged_reporters_from_comments(gh.list_issue_comments(num))
        merged_reporters_by_issue[num] = merged
        author = (issue.get("user") or {}).get("login")
        if author:
            gh.get_user_created_at(author, user_cache)
        for login in reactors:
            gh.get_user_created_at(login, user_cache)
        for login in merged:
            gh.get_user_created_at(login, user_cache)

    entries = build_advisory_entries(
        issues,
        reactions_by_issue,
        user_cache,
        merged_reporters_by_issue=merged_reporters_by_issue,
    )
    open_issues = build_open_issues_map(issues)
    publish_if_changed(gh, entries, open_issues, publish=args.publish)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
