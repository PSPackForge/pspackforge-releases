#!/usr/bin/env python3
"""
Deterministic intake auto-labeler for PSPackForge/pspackforge-releases.

Parses structured issue form fields (`Area of the App`, `Platform`,
`PS5 / PS4 Firmware & Tools`) and applies matching `area:*` and `platform:*`
labels without modifying maintainer triage labels.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from typing import Any

AREA_OPTION_TO_LABEL = {
    "catalog & feeds": "area: catalog",
    "downloads & connectors": "area: downloads",
    "staging & archive extraction": "area: staging-workshop",
    "workshop & packaging": "area: staging-workshop",
    "ps5 / ps4 console, helper & storage": "area: console-storage",
    "ps5 console & storage": "area: console-storage",
    "payloads & jailbreak host": "area: payloads-jailbreak",
    "file manager / viewer / editor": "area: file-manager",
    "settings & ui": "area: ui-a11y",
}


def parse_form_sections(body: str | None) -> dict[str, str]:
    if not body:
        return {}
    sections: dict[str, str] = {}
    pattern = re.compile(r"^###\s+(.+?)\s*\n(.*?)(?=^###\s+|\Z)", re.M | re.S)
    for match in pattern.finditer(body):
        heading = match.group(1).strip().lower()
        val = match.group(2).strip()
        if val and val != "_No response_":
            sections[heading] = val
    return sections


def infer_labels_for_issue(body: str | None, existing_labels: list[str] | None = None) -> list[str]:
    """Return sorted list of new `area:*` / `platform:*` labels to add."""
    existing = {lbl.strip().lower() for lbl in (existing_labels or [])}
    sections = parse_form_sections(body)
    to_add: set[str] = set()

    area_val = sections.get("area of the app", "").strip().lower()
    if area_val in AREA_OPTION_TO_LABEL:
        lbl = AREA_OPTION_TO_LABEL[area_val]
        if lbl not in existing:
            to_add.add(lbl)
        if area_val == "ps5 / ps4 console, helper & storage" and "helper" in (body or "").lower():
            if "area: ps5-helper" not in existing:
                to_add.add("area: ps5-helper")

    platform_sources = " ".join(
        [
            sections.get("platform", ""),
            sections.get("ps5 / ps4 firmware & tools (if applicable)", ""),
            sections.get("ps5 firmware & tools (if applicable)", ""),
        ]
    )
    if re.search(r"\bps5\b|ppsa\d{5}", platform_sources, re.I) and "platform: ps5" not in existing:
        to_add.add("platform: ps5")
    if re.search(r"\bps4\b|cusa\d{5}|goldhen", platform_sources, re.I) and "platform: ps4" not in existing:
        to_add.add("platform: ps4")

    return sorted(to_add)


def _gh_request(method: str, path: str, token: str, payload: dict[str, Any] | None = None) -> Any:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "PSPackForge-AutoLabel/1.0",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply deterministic area/platform labels to an issue")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "PSPackForge/pspackforge-releases"))
    parser.add_argument("--issue", type=int, required=True)
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("GITHUB_TOKEN is required.", file=sys.stderr)
        return 1

    issue = _gh_request("GET", f"/repos/{args.repo}/issues/{args.issue}", token)
    if not isinstance(issue, dict) or issue.get("pull_request"):
        return 0

    existing = [lbl.get("name", "") for lbl in issue.get("labels", []) if lbl.get("name")]
    to_add = infer_labels_for_issue(issue.get("body"), existing)
    if not to_add:
        print(f"Issue #{args.issue}: no additional intake labels needed.")
        return 0

    _gh_request("POST", f"/repos/{args.repo}/issues/{args.issue}/labels", token, {"labels": to_add})
    print(f"Issue #{args.issue}: added labels {to_add}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
