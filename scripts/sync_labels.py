#!/usr/bin/env python3
"""
Zero-dependency GitHub label synchronizer for .github/labels.yml.

Reads a simple YAML list of `- name`, `color`, `description` entries,
validates them against GitHub's label constraints, and upserts them
into a repository using GITHUB_TOKEN or `gh auth token`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

HEX_COLOR_RE = re.compile(r"^[0-9a-fA-F]{6}$")


def _unquote(val: str) -> str:
    s = val.strip()
    if len(s) >= 2 and ((s[0] == '"' and s[-1] == '"') or (s[0] == "'" and s[-1] == "'")):
        return s[1:-1]
    return s


def parse_labels_yaml(raw_text: str) -> list[dict[str, str]]:
    """Parse .github/labels.yml without external PyYAML dependency."""
    labels: list[dict[str, str]] = []
    current: dict[str, str] | None = None

    for line_no, raw_line in enumerate(raw_text.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- "):
            if current is not None:
                labels.append(current)
            current = {}
            stripped = stripped[2:].strip()
        if current is None:
            raise ValueError(f"Line {line_no}: expected '- name: ...' list entry")
        if ":" not in stripped:
            raise ValueError(f"Line {line_no}: expected 'key: value', got {stripped!r}")
        key, value = stripped.split(":", 1)
        current[key.strip()] = _unquote(value)

    if current is not None:
        labels.append(current)

    seen: set[str] = set()
    for idx, item in enumerate(labels, start=1):
        name = item.get("name", "").strip()
        color = item.get("color", "").strip().lstrip("#").lower()
        desc = item.get("description", "").strip()
        if not name:
            raise ValueError(f"Label #{idx} is missing 'name'")
        lowered = name.lower()
        if lowered in seen:
            raise ValueError(f"Duplicate label name in labels.yml: {name!r}")
        seen.add(lowered)
        if not HEX_COLOR_RE.match(color):
            raise ValueError(f"Label {name!r} has invalid 6-hex color: {item.get('color')!r}")
        if len(desc) > 100:
            raise ValueError(f"Label {name!r} description exceeds 100 chars ({len(desc)})")
        item["name"] = name
        item["color"] = color
        item["description"] = desc

    return labels


def resolve_github_token() -> str:
    env_token = os.environ.get("GITHUB_TOKEN", "").strip()
    if env_token:
        return env_token
    try:
        out = subprocess.check_output(["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL)
        return out.strip()
    except Exception:
        return ""


def _gh_request(method: str, path: str, token: str, payload: dict[str, Any] | None = None) -> Any:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "PSPackForge-LabelSync/1.0",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else None


def fetch_existing_labels(repo: str, token: str) -> dict[str, dict[str, str]]:
    existing: dict[str, dict[str, str]] = {}
    page = 1
    while True:
        batch = _gh_request("GET", f"/repos/{repo}/labels?per_page=100&page={page}", token)
        if not batch:
            break
        for lbl in batch:
            name = lbl.get("name", "")
            existing[name.lower()] = {
                "name": name,
                "color": (lbl.get("color") or "").lower(),
                "description": (lbl.get("description") or "").strip(),
            }
        if len(batch) < 100:
            break
        page += 1
    return existing


def plan_label_sync(
    desired: list[dict[str, str]],
    existing: dict[str, dict[str, str]],
    prune: bool = False,
) -> dict[str, list[dict[str, str]]]:
    create: list[dict[str, str]] = []
    update: list[dict[str, str]] = []
    unchanged: list[dict[str, str]] = []
    delete: list[dict[str, str]] = []

    desired_keys = {item["name"].lower() for item in desired}
    for item in desired:
        cur = existing.get(item["name"].lower())
        if cur is None:
            create.append(item)
        elif (
            cur["name"] != item["name"]
            or cur["color"] != item["color"]
            or cur["description"] != item["description"]
        ):
            update.append(item)
        else:
            unchanged.append(item)

    if prune:
        for key, cur in existing.items():
            if key not in desired_keys:
                delete.append(cur)

    return {"create": create, "update": update, "unchanged": unchanged, "delete": delete}


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync .github/labels.yml to GitHub repository")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "PSPackForge/pspackforge-releases"))
    parser.add_argument("--file", default=".github/labels.yml")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--prune", action="store_true")
    args = parser.parse_args()

    labels_path = Path(args.file)
    desired = parse_labels_yaml(labels_path.read_text(encoding="utf-8"))

    token = resolve_github_token()
    if not token:
        print("GITHUB_TOKEN (or authenticated `gh` CLI) is required.", file=sys.stderr)
        return 1

    existing = fetch_existing_labels(args.repo, token)
    plan = plan_label_sync(desired, existing, prune=args.prune)

    print(
        f"Label sync plan for {args.repo}: "
        f"{len(plan['create'])} create, {len(plan['update'])} update, "
        f"{len(plan['unchanged'])} unchanged, {len(plan['delete'])} delete"
    )

    if args.dry_run:
        for item in plan["create"]:
            print(f"  + CREATE {item['name']} (#{item['color']})")
        for item in plan["update"]:
            print(f"  ~ UPDATE {item['name']} (#{item['color']})")
        for item in plan["delete"]:
            print(f"  - DELETE {item['name']}")
        return 0

    for item in plan["create"]:
        _gh_request("POST", f"/repos/{args.repo}/labels", token, item)
        print(f"  + Created {item['name']}")

    for item in plan["update"]:
        encoded = urllib.parse.quote(item["name"], safe="")
        _gh_request(
            "PATCH",
            f"/repos/{args.repo}/labels/{encoded}",
            token,
            {
                "new_name": item["name"],
                "color": item["color"],
                "description": item["description"],
            },
        )
        print(f"  ~ Updated {item['name']}")

    for item in plan["delete"]:
        encoded = urllib.parse.quote(item["name"], safe="")
        try:
            _gh_request("DELETE", f"/repos/{args.repo}/labels/{encoded}", token)
            print(f"  - Deleted {item['name']}")
        except urllib.error.HTTPError as exc:
            if exc.code != 404:
                raise

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
