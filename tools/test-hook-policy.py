"""Offline hook contract checks; no fixture command is ever executed."""

import argparse
import importlib
from pathlib import Path
import sys
import tempfile
import unittest


parser = argparse.ArgumentParser()
parser.add_argument("--hooks", type=Path, required=True)
options, remaining = parser.parse_known_args()
sys.argv = [sys.argv[0], *remaining]
sys.path.insert(0, str(options.hooks.resolve()))
policy = importlib.import_module("policy")
common = importlib.import_module("common")


class HookContract(unittest.TestCase):
    def denied(self, text, tool="Bash"):
        result = policy.guard({"hook_event_name": "PreToolUse", "tool_name": tool,
                               "cwd": str(common.ROOT), "tool_input": {"command": text}})
        return result.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"

    def test_literal_documentation_and_search_patterns_are_data(self):
        for text in [
            "rg -n 'process.env|ENV.fetch|git commit|npm install' instructions/",
            "rg --files -g '!**/.env*' -g '!**/credentials*' .",
            "find . -name '.env'",
            "git log -1 --format='git commit: old message'",
            "printf '%s' 'git commit; process.env; .env; npm install'",
            "echo 'Literal $API_TOKEN is documentation'",
            "cat <<'TEXT' > hook-audit.md\nUse ENV.fetch and git commit manually; don't read .env.\nTEXT\n",
            "python3 - <<'PY'\nreport = 'git commit; process.env; .env'\nprint(report)\nPY\n",
            "apply_patch <<'PATCH'\n*** Begin Patch\n*** Add File: hook-audit.md\n+Use process.env and git commit manually.\n*** End Patch\nPATCH\n",
        ]:
            with self.subTest(text=text):
                self.assertFalse(self.denied(text))

    def test_multiline_quoted_arguments_are_single_shell_words(self):
        commands = [
            "python3 -c 'from pathlib import Path\nprint(Path(\"AGENTS.md\").exists())'",
            "printf '%s' 'documentation\nwith an apostrophe: don'\\''t execute git commit'",
        ]
        for text in commands:
            with self.subTest(text=text):
                self.assertFalse(self.denied(text))
        self.assertTrue(self.denied(commands[0] + "\ngit add source.py"))

    def test_hash_object_is_read_only_without_write_option(self):
        for text in ["git hash-object AGENTS.md", "git -C . hash-object --stdin"]:
            with self.subTest(text=text):
                self.assertFalse(self.denied(text))
        for text in ["git hash-object -w AGENTS.md", "git hash-object -wt blob AGENTS.md", "git hash-object .env"]:
            with self.subTest(text=text):
                self.assertTrue(self.denied(text))

    def test_git_inspection_remains_available(self):
        for text in ["git status --short", "git merge-base HEAD origin/main", "git -C . diff --check",
                     "git log --grep commit", "cat .ruby-version"]:
            with self.subTest(text=text):
                self.assertFalse(self.denied(text))

    def test_git_mutations_are_operator_only(self):
        for text in ["git add a", "git -C . commit -m message", "git merge other", "git push",
                     "git update-index --add a", "git branch new", "git tag new", "git worktree add worker",
                     "git reset --hard", "git restore a", "git stash push", "git commit-tree TREE"]:
            with self.subTest(text=text):
                self.assertTrue(self.denied(text))

    def test_nested_execution_is_checked(self):
        for text in ["bash -lc 'git add a'", "eval 'git add a'", "env FOO=bar git add a", "timeout 5 git add a",
                     "cat <(git add a)", "sh <<< 'git add a'",
                     "echo \"$(git add a)\"", "cat <<'END' | sh\ngit add a\nEND\n",
                     "sh <<'END'\ngit add a\nEND\n", "printf '%s' 'git add a' | sh",
                     "python3 - <<'PY'\nimport os\nos.system('git add a')\nPY\n",
                     "python3 - <<'PY'\nimport subprocess\nsubprocess.run(['git', 'add', 'a'])\nPY\n"]:
            with self.subTest(text=text):
                self.assertTrue(self.denied(text))

    def test_secret_access_and_dumps_remain_denied(self):
        for text in ["cat .env", "head .env.test", "cat config/master.key", "cat credentials.json",
                     "rg -f .env src", "git --no-pager show HEAD:.env", "git diff -- .env",
                     "cat ~/.npmrc", "git show HEAD:.env", "printenv", "env", "set", "export -p",
                     "cat < .env", "cat /proc/self/environ",
                     "cat credentials-prod/db.yml", "cat config/credentials.d/token",
                     "python3 -c 'import os; print(os.environ)'",
                     "python3 -c 'import os; print(os.getenv(\"API_TOKEN\"))'",
                     "ruby -e 'puts ENV.fetch(\"DATABASE_URL\")'", "node -e 'console.log(process.env)'",
                     'echo "$API_TOKEN"']:
            with self.subTest(text=text):
                self.assertTrue(self.denied(text))

    def test_public_runtime_variable_check_is_allowed(self):
        for name in ["TMPPREFIX", "YARN_CACHE_FOLDER", "VITEST_CACHE_DIR"]:
            with self.subTest(name=name):
                self.assertFalse(self.denied("python3 -c 'import os; print(os.getenv(\"" + name + "\"))'"))
        for text in ["env TEST_ENV_NUMBER=2 ruby -v", "ruby -e 'abort unless ENV.fetch(\"TEST_ENV_NUMBER\", \"\") == \"2\"'",
                     "python3 -c 'import os; print(\"CODEX_THREAD_ID\" in os.environ)'",
                     "python3 -c 'import os; print(os.getenv(\"HYPOTHESIS_PROFILE\"))'"]:
            with self.subTest(text=text):
                self.assertFalse(self.denied(text))

    def test_literal_os_unlink_and_rmdir_are_not_reclassified_as_path_methods(self):
        for code in [
            "import os; os.unlink(\"tmp/owned.txt\")",
            "import os; os.rmdir(\"tmp/owned-directory\")",
            "from pathlib import Path; Path(\"tmp/owned.txt\").unlink()",
        ]:
            with self.subTest(code=code):
                self.assertFalse(self.denied("python3 -c '" + code + "'"))
        for code in [
            "import os; os.unlink(\"/tmp/foreign.txt\")",
            "import os; os.rmdir(\"../foreign\")",
            "import os; os.unlink(target)",
            "target.unlink()",
        ]:
            with self.subTest(code=code):
                self.assertTrue(self.denied("python3 -c '" + code + "'"))

    def test_external_and_unresolved_mutation_is_denied(self):
        for text in ["rm /tmp/another-session-file", "rm ../outside", 'rm "/Users/example/external file"',
                     "rm -rf /", "rm -rf .", "rm $TARGET", "find . -delete", ":(){ :|:& };:",
                     "cp /dev/null state.db", "chmod -R 777 /",
                     "mv source /tmp/other-session", "truncate -s 0 /tmp/other-session"]:
            with self.subTest(text=text):
                self.assertTrue(self.denied(text))

    def test_only_existing_symlink_target_inside_root_is_allowed(self):
        with tempfile.TemporaryDirectory(prefix="hook-target-", dir=common.ROOT) as inside:
            with tempfile.TemporaryDirectory(prefix="hook-outside-") as outside:
                link = Path(inside) / "external"
                link.symlink_to(outside, target_is_directory=True)
                self.assertTrue(self.denied("rm " + str(link / "file")))
                self.assertFalse(self.denied("rm " + str(Path(inside) / "owned.txt")))
                alias = Path(inside) / "secret-alias"
                alias.symlink_to(Path(inside) / ".env.synthetic")
                self.assertTrue(self.denied("cat " + str(alias)))

    def test_workdir_outside_root_is_rejected(self):
        # The dispatcher converts this validation error into a supported denial.
        with self.assertRaisesRegex(ValueError, "outside installed root"):
            policy.guard({"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": str(common.ROOT),
                          "tool_input": {"command": "git status", "workdir": "/"}})

    def test_patch_checks_paths_and_does_not_scan_literal_content(self):
        for target, expected in [("hook-audit.md", False), (".codex/hooks/policy.json", False),
                                 (".env", True), ("state.db", True), ("../outside", True), (".git/index", True)]:
            text = "*** Begin Patch\n*** Add File: " + target + "\n+git commit; ENV.fetch; .env\n*** End Patch"
            with self.subTest(target=target):
                self.assertEqual(self.denied(text, "apply_patch"), expected)
        text = "*** Begin Patch\n*** Update File: hook-audit.md\n*** Move to: ../outside\n@@\n-old\n+new\n*** End Patch"
        self.assertTrue(self.denied(text, "apply_patch"))


if __name__ == "__main__":
    unittest.main()
