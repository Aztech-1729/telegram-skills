"""Offline tests of immutable release publication; no GitHub writes."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import automation_github as a


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.sha = "a" * 40
        for name in (".codex-plugin", ".claude-plugin"):
            (self.root / name).mkdir()
            (self.root / name / "plugin.json").write_text('{"version":"1.2.3"}')
        self.event = self.root / "event.json"
        self.run = {"repository": {"full_name": a.REPO},
                    "head_repository": {"full_name": a.REPO},
                    "name": "Validate skill pack", "conclusion": "success",
                    "head_branch": "main", "event": "push",
                    "path": ".github/workflows/validate.yml", "head_sha": self.sha}
        self.enterContext(patch.object(a, "ROOT", self.root))
        self.protect = self.enterContext(patch.object(a, "protected"))
        self.head = self.enterContext(patch.object(a.subprocess, "check_output", return_value=self.sha))
        self.api = self.enterContext(patch.object(a, "api"))
        self.api.side_effect = [{"commit": {"sha": self.sha}}, None, None, {}]

    def invoke(self):
        self.event.write_text(json.dumps({"workflow_run": self.run}))
        a.release(self.event)

    def test_release_targets_exact_validated_sha(self):
        self.invoke()
        self.protect.assert_called_once()
        path, method, body = self.api.call_args.args
        self.assertEqual((path, method), (f"repos/{a.REPO}/releases", "POST"))
        self.assertEqual(body["target_commitish"], self.sha)
        self.assertEqual(body["tag_name"], "v1.2.3")

    def test_ignores_untrusted_or_unsuccessful_runs(self):
        original = self.run.copy()
        for key, value in (("event", "pull_request"), ("head_branch", "other"),
                           ("conclusion", "failure"), ("path", "other"),
                           ("head_repository", {"full_name": "other/repo"})):
            self.run = {**original, key: value}
            self.invoke()
        self.api.assert_not_called()

    def test_stale_main_and_checkout_do_not_publish(self):
        self.api.side_effect = [{"commit": {"sha": "b" * 40}}]
        self.invoke()
        self.assertEqual(self.api.call_count, 1)
        self.api.reset_mock()
        self.api.side_effect = [{"commit": {"sha": self.sha}}]
        self.head.return_value = "b" * 40
        self.invoke()
        self.assertEqual(self.api.call_count, 1)

    def test_mismatched_versions_fail_closed(self):
        (self.root / ".claude-plugin/plugin.json").write_text('{"version":"1.2.4"}')
        with self.assertRaises(RuntimeError):
            self.invoke()
        self.assertEqual(self.api.call_count, 1)

    def test_existing_release_is_idempotent(self):
        self.api.side_effect = [{"commit": {"sha": self.sha}}, {"id": 1}]
        self.invoke()
        self.assertEqual(self.api.call_count, 2)

    def test_existing_tag_is_never_overwritten(self):
        self.api.side_effect = [{"commit": {"sha": self.sha}}, None, {"ref": "refs/tags/v1.2.3"}]
        with self.assertRaises(RuntimeError):
            self.invoke()
        self.assertEqual(self.api.call_count, 3)


if __name__ == "__main__":
    unittest.main()
