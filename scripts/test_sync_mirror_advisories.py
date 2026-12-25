import unittest
from datetime import datetime, timedelta, timezone

from sync_mirror_advisories import (
    build_advisory_entries,
    build_open_issues_map,
    extract_merged_reporters_from_comments,
    is_safe_probe_url,
    normalize_mirror_flag_key,
    normalize_reason_id,
    parse_dead_link_issue_body,
    sanitize_mirror_url,
)


def _iso_days_ago(now: datetime, days: int) -> str:
    return (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")


class TestMirrorAdvisoriesSync(unittest.TestCase):
    def test_url_sanitization_and_key_normalization_match_frontend(self) -> None:
        raw = "http://User:Pass@1Fichier.com/?id=abc123&token=secret&utm_source=x#frag"
        self.assertEqual(sanitize_mirror_url(raw), "http://1fichier.com/?id=abc123")
        self.assertEqual(
            normalize_mirror_flag_key(raw),
            "https://1fichier.com/?id=abc123",
        )
        self.assertEqual(
            normalize_mirror_flag_key("https://1fichier.com/?b=2&a=1&X-Amz-Signature=sig"),
            "https://1fichier.com/?a=1&b=2",
        )

    def test_parses_yaml_form_and_markdown_fallback_bodies(self) -> None:
        yaml_body = (
            "### Title ID\n\nPPSA14002\n\n"
            "### Mirror Provider\n\nArchive.org\n\n"
            "### Sanitized Mirror URL\n\nhttps://archive.org/download/test/file.pkg\n\n"
            "### Issue Type\n\nAd redirect / fake buttons\n\n"
            "### Additional Notes (Optional)\n\n_No response_\n"
        )
        parsed_yaml = parse_dead_link_issue_body(yaml_body)
        self.assertEqual(parsed_yaml["titleId"], "PPSA14002")
        self.assertEqual(parsed_yaml["provider"], "Archive.org")
        self.assertEqual(parsed_yaml["url"], "https://archive.org/download/test/file.pkg")
        self.assertEqual(parsed_yaml["reason"], "Ad redirect / fake buttons")
        self.assertNotIn("notes", parsed_yaml)

        md_body = (
            "### Mirror Details\n"
            "- **Title:** Baldur's Gate 3 (`PPSA14002` · PS5)\n"
            "- **Provider:** Archive.org\n"
            "- **Issue Type:** Dead / removed\n"
            "- **Sanitized Mirror URL:** `https://archive.org/download/bg3/game.ffpfsc`\n"
        )
        parsed_md = parse_dead_link_issue_body(md_body)
        self.assertEqual(parsed_md["titleId"], "PPSA14002")
        self.assertEqual(parsed_md["provider"], "Archive.org")
        self.assertEqual(parsed_md["url"], "https://archive.org/download/bg3/game.ffpfsc")
        self.assertEqual(parsed_md["reason"], "Dead / removed")

    def test_normalize_reason_id_handles_canonical_and_free_text_inputs(self) -> None:
        self.assertEqual(normalize_reason_id("Dead / removed"), "dead")
        self.assertEqual(normalize_reason_id("Ad redirect / fake buttons"), "ad_redirect")
        self.assertEqual(normalize_reason_id("Wrong or fake file"), "wrong_file")
        self.assertEqual(normalize_reason_id("Login / region blocked"), "access_blocked")
        self.assertEqual(normalize_reason_id("fake download buttons & redirect"), "ad_redirect")
        self.assertEqual(normalize_reason_id("corrupt archive / wrong file"), "wrong_file")
        self.assertEqual(normalize_reason_id("login required (HTTP 403)"), "access_blocked")
        self.assertEqual(normalize_reason_id("404 removed"), "dead")
        self.assertEqual(normalize_reason_id(None), "dead")

    def test_safe_probe_allowlist_blocks_private_ips_and_unknown_hosts(self) -> None:
        self.assertTrue(is_safe_probe_url("https://archive.org/download/test/game.pkg"))
        self.assertTrue(is_safe_probe_url("https://ia800100.us.archive.org/test.pkg"))
        self.assertFalse(is_safe_probe_url("http://192.168.1.10/game.pkg"))
        self.assertFalse(is_safe_probe_url("https://localhost/game.pkg"))
        self.assertFalse(is_safe_probe_url("https://1fichier.com/?abc123"))

    def test_anti_sybil_and_graduated_thresholds(self) -> None:
        now = datetime(2026, 12, 24, 16, 0, 0, tzinfo=timezone.utc)
        old_users = {f"vet{i}": _iso_days_ago(now, 60) for i in range(1, 7)}
        new_users = {f"new{i}": _iso_days_ago(now, 5) for i in range(1, 6)}
        users = {**old_users, **new_users}

        def make_issue(num: int, url: str, author: str, labels: list[str]) -> dict:
            return {
                "number": num,
                "html_url": f"https://github.com/PSPackForge/pspackforge-releases/issues/{num}",
                "user": {"login": author},
                "labels": [{"name": l} for l in labels],
                "created_at": "2026-12-24T12:00:00Z",
                "updated_at": "2026-12-24T13:00:00Z",
                "body": f"### Title ID\n\nPPSA0000{num}\n\n### Mirror Provider\n\n1Fichier\n\n### Sanitized Mirror URL\n\n{url}\n\n### Issue Type\n\nAd redirect / fake buttons\n",
            }

        issues = [
            # Below threshold (only 1 veteran + 4 new accounts < 30 days) -> unlisted
            make_issue(1, "https://1fichier.com/?id=unlisted", "vet1", ["dead-link"]),
            # 3 veterans -> warn
            make_issue(2, "https://1fichier.com/?id=warn3", "vet1", ["dead-link"]),
            # 5 veterans (1 author + 4 reactions) -> hide
            make_issue(3, "https://1fichier.com/?id=hide5", "vet1", ["dead-link"]),
            # verified-dead + 2 veterans -> hide
            make_issue(4, "https://archive.org/download/dead2", "vet1", ["dead-link", "verified-dead"]),
            # false-positive excludes even with 5 veterans
            make_issue(5, "https://1fichier.com/?id=fp", "vet1", ["dead-link", "false-positive"]),
        ]
        reactions = {
            1: ["new1", "new2", "new3", "new4"],
            2: ["vet2", "vet3"],
            3: ["vet2", "vet3", "vet4", "vet5"],
            4: ["vet2"],
            5: ["vet2", "vet3", "vet4", "vet5"],
        }

        entries = build_advisory_entries(issues, reactions, users, now=now)
        by_url = {e["url"]: e for e in entries}

        self.assertNotIn("https://1fichier.com/?id=unlisted", by_url)
        self.assertNotIn("https://1fichier.com/?id=fp", by_url)

        self.assertEqual(by_url["https://1fichier.com/?id=warn3"]["action"], "warn")
        self.assertEqual(by_url["https://1fichier.com/?id=warn3"]["confirmations"], 3)
        self.assertEqual(by_url["https://1fichier.com/?id=warn3"]["verifiedBy"], "community")

        self.assertEqual(by_url["https://1fichier.com/?id=hide5"]["action"], "hide")
        self.assertEqual(by_url["https://1fichier.com/?id=hide5"]["confirmations"], 5)

        self.assertEqual(by_url["https://archive.org/download/dead2"]["action"], "hide")
        self.assertEqual(by_url["https://archive.org/download/dead2"]["verifiedBy"], "probe")

    def test_merged_duplicate_reporters_and_open_issues_map(self) -> None:
        now = datetime(2026, 12, 24, 16, 0, 0, tzinfo=timezone.utc)
        users = {f"vet{i}": _iso_days_ago(now, 60) for i in range(1, 5)}
        users["new1"] = _iso_days_ago(now, 5)

        comments = [
            {"body": "<!-- pspf-dup-reporter: vet2 -->\n<!-- pspf-dup-issue: 11 -->\nMerged"},
            {"body": "<!-- pspf-dup-reporter: vet3 -->\n<!-- pspf-dup-issue: 12 -->\nMerged"},
            {"body": "<!-- pspf-dup-reporter: new1 -->\n<!-- pspf-dup-issue: 13 -->\nMerged"},
        ]
        merged = extract_merged_reporters_from_comments(comments)
        self.assertEqual(merged, ["vet2", "vet3", "new1"])

        issues = [
            {
                "number": 10,
                "html_url": "https://github.com/PSPackForge/pspackforge-releases/issues/10",
                "user": {"login": "vet1"},
                "labels": [{"name": "dead-link"}],
                "created_at": "2026-12-24T12:00:00Z",
                "updated_at": "2026-12-24T13:00:00Z",
                "body": "### Sanitized Mirror URL\n\nhttps://1fichier.com/?id=merged3\n\n### Issue Type\n\nAd redirect / fake buttons\n",
            },
            {
                "number": 14,
                "html_url": "https://github.com/PSPackForge/pspackforge-releases/issues/14",
                "user": {"login": "vet1"},
                "labels": [{"name": "dead-link"}],
                "created_at": "2026-12-24T12:00:00Z",
                "updated_at": "2026-12-24T13:00:00Z",
                "body": "### Sanitized Mirror URL\n\nhttps://1fichier.com/?id=pending1\n",
            },
            {
                "number": 15,
                "html_url": "https://github.com/PSPackForge/pspackforge-releases/issues/15",
                "user": {"login": "vet1"},
                "labels": [{"name": "dead-link"}, {"name": "false-positive"}],
                "created_at": "2026-12-24T12:00:00Z",
                "updated_at": "2026-12-24T13:00:00Z",
                "body": "### Sanitized Mirror URL\n\nhttps://1fichier.com/?id=ignored\n",
            },
        ]

        entries = build_advisory_entries(
            issues,
            reactions_by_issue={},
            user_created_by_login=users,
            merged_reporters_by_issue={10: merged},
            now=now,
        )
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["url"], "https://1fichier.com/?id=merged3")
        self.assertEqual(entries[0]["confirmations"], 3)
        self.assertEqual(entries[0]["action"], "warn")

        open_issues = build_open_issues_map(issues)
        self.assertEqual(
            open_issues,
            {
                "https://1fichier.com/?id=merged3": "https://github.com/PSPackForge/pspackforge-releases/issues/10",
                "https://1fichier.com/?id=pending1": "https://github.com/PSPackForge/pspackforge-releases/issues/14",
            },
        )


if __name__ == "__main__":
    unittest.main()
