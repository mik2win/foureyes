"""Regression checks for metadata-only exact denial inventory."""

import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "codex/.agents/tools/refresh-private-denials.py"
spec = importlib.util.spec_from_file_location("private_inventory", HELPER)
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)
CONFIG = policy.SECTION + '\n".env.test" = "read"\n".codex" = "read"\n' + policy.START + '\n"config/master.key" = "deny"\n' + policy.END + '\n\n[other]\nvalue = true\n'


class PrivateInventory(unittest.TestCase):
    def test_scans_names_and_prunes_private_directories_without_opening_files(self):
        rows = [
            ("/workspace", ["secrets", "src", "linked"], [".env.test", ".env.other", "local.key"]),
            ("/workspace/src", [], [".env", "credentials.rb", "credentials.yml.enc"]),
        ]
        with patch.object(policy.os, "walk", return_value=iter(rows)), patch.object(Path, "is_symlink", return_value=False), patch("builtins.open", side_effect=AssertionError("contents opened")), patch.object(Path, "open", side_effect=AssertionError("contents opened")):
            found = policy.inventory(Path("/workspace"), {".env.test"})
        self.assertEqual(found, {"secrets", ".env.other", "local.key", "src/.env", "src/credentials.yml.enc"})
        self.assertEqual(rows[0][1], ["src", "linked"])

    def test_refresh_retains_missing_known_paths_and_surrounding_policy(self):
        with patch.object(policy, "inventory", return_value={"new/private.key"}):
            candidate, total, added = policy.refreshed(Path("/workspace"), CONFIG)
        self.assertIn('"config/master.key" = "deny"', candidate)
        self.assertIn('"new/private.key" = "deny"', candidate)
        self.assertTrue(candidate.endswith('\n\n[other]\nvalue = true\n'))
        self.assertIn('".env.test" = "read"', candidate)
        self.assertEqual((total, added), (2, 1))

    def test_does_not_convert_unapproved_glob_mode(self):
        with self.assertRaisesRegex(ValueError, "operator-approved"):
            policy.refreshed(Path("/workspace"), CONFIG.replace(policy.START, "# absent"))

    def test_does_not_drop_manual_non_inventory_content(self):
        with self.assertRaisesRegex(ValueError, "exact deny rules only"):
            policy.refreshed(Path("/workspace"), CONFIG.replace(policy.START, policy.START + '\n"custom" = "read"'))

    def test_rejects_glob_metacharacters_in_path_names(self):
        with patch.object(policy, "inventory", return_value={"a*/private.key"}), self.assertRaisesRegex(ValueError, "glob metacharacters"):
            policy.refreshed(Path("/workspace"), CONFIG)

    def test_inventory_errors_do_not_produce_a_partial_policy(self):
        def walk(*args, **kwargs):
            kwargs["onerror"](PermissionError("fixture cannot be scanned"))
        with patch.object(policy.os, "walk", side_effect=walk), self.assertRaises(PermissionError):
            policy.inventory(Path("/workspace"), set())


if __name__ == "__main__":
    unittest.main()
