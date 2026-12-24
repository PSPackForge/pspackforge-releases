import unittest
from pathlib import Path

from auto_label_issue import infer_labels_for_issue
from sync_labels import parse_labels_yaml, plan_label_sync

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestIssueManagement(unittest.TestCase):
    def test_labels_yml_schema_and_required_labels(self) -> None:
        raw = (REPO_ROOT / ".github" / "labels.yml").read_text(encoding="utf-8")
        labels = parse_labels_yaml(raw)
        names = {item["name"] for item in labels}

        required = {
            "type: bug",
            "type: feature",
            "type: chore",
            "type: docs",
            "type: question",
            "priority: critical",
            "priority: high",
            "priority: medium",
            "priority: low",
            "status: needs-triage",
            "status: needs-info",
            "status: ready-for-agent",
            "status: needs-maintainer",
            "status: blocked",
            "area: catalog",
            "area: downloads",
            "area: staging-workshop",
            "area: console-storage",
            "area: ps5-helper",
            "area: payloads-jailbreak",
            "area: file-manager",
            "area: ui-a11y",
            "platform: ps5",
            "platform: ps4",
            "dead-link",
            "verified-dead",
            "confirmed",
            "hide-mirror",
            "false-positive",
            "keep-active",
            "good first issue",
            "help wanted",
            "duplicate",
            "wontfix",
            "invalid",
        }
        self.assertTrue(required.issubset(names), f"Missing labels: {required - names}")

    def test_label_sync_plan_creates_updates_and_preserves(self) -> None:
        desired = [
            {"name": "type: bug", "color": "d73a4a", "description": "Bug"},
            {"name": "type: feature", "color": "0e8a16", "description": "Feature"},
        ]
        existing = {
            "type: bug": {"name": "type: bug", "color": "d73a4a", "description": "Old"},
            "custom": {"name": "custom", "color": "111111", "description": "Keep"},
        }
        plan = plan_label_sync(desired, existing, prune=False)
        self.assertEqual([i["name"] for i in plan["create"]], ["type: feature"])
        self.assertEqual([i["name"] for i in plan["update"]], ["type: bug"])
        self.assertEqual(plan["delete"], [])

    def test_auto_label_infers_area_and_platform(self) -> None:
        body = (
            "### Area of the App\n\nPayloads & Jailbreak Host\n\n"
            "### PS5 / PS4 Firmware & Tools (if applicable)\n\nPS4 11.00 GoldHEN\n"
        )
        self.assertEqual(
            infer_labels_for_issue(body, existing_labels=["type: bug", "status: needs-triage"]),
            ["area: payloads-jailbreak", "platform: ps4"],
        )

        dead_link_body = "### Platform\n\nPS5\n\n### Sanitized Mirror URL\n\nhttps://archive.org/x\n"
        self.assertEqual(
            infer_labels_for_issue(dead_link_body, existing_labels=["dead-link", "area: catalog"]),
            ["platform: ps5"],
        )


if __name__ == "__main__":
    unittest.main()
