#!/usr/bin/env python3
"""Safe direct handler fixtures; never run the command strings being classified.

python3 tools/tests/test_codex_hooks.py [--report <ordinary-output.json>]
Native delivery/trust is intentionally outside this suite.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
PAYLOAD = REPO / "codex"
RECORDS = []


class Hooks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="foureyes-hooks-")
        self.base = Path(self.temp.name)
        self.root = self.base / "installed project"
        shutil.copytree(PAYLOAD / ".codex/hooks", self.root / ".codex/hooks")
        shutil.copy(PAYLOAD / ".codex/hooks.json", self.root / ".codex/hooks.json")
        self.subdir = self.root / "src"
        self.subdir.mkdir()
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.log = self.base / "launches.txt"
        self.env = {"PATH": str(self.bin) + os.pathsep + os.defpath,
                    "PROBE_LOG": str(self.log), "PYTHONDONTWRITEBYTECODE": "1"}
        self.fake("git", 'case "$*" in *branch*) echo fixture;; *log*) echo "fixture commit";; *rev-list*) echo 2;; *diff*) echo "1 file changed";; *status*) echo " M ordinary.py";; esac')
        for tool in ("ruff", "black", "prettier", "npx", "bundle", "rubocop", "gofmt", "rustfmt", "lint-probe", "test-probe", "format-probe", "board-probe", "osascript"):
            self.fake(tool, 'printf "%s\\n" "' + tool + ':$*" >> "$PROBE_LOG"; exit 1')
        self.set_profile()

    def tearDown(self):
        self.temp.cleanup()

    def fake(self, name, body):
        path = self.bin / name
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o755)

    def set_profile(self, format_command="format-probe {path}"):
        file = self.root / ".agents/PROJECT.md"
        file.parent.mkdir(exist_ok=True)
        file.write_text("## Commands\n\n| Command | Value |\n|---|---|\n"
                        "| format | `" + format_command + "` |\n"
                        "| lint | `lint-probe` |\n| test:targeted | `test-probe` |\n"
                        "| board:status | `board-probe status` |\n| board:lint | `board-probe lint` |\n")

    def optin(self, **kwargs):
        file = self.root / ".codex/hooks/automation.json"
        data = json.loads(file.read_text())
        data.update(kwargs)
        file.write_text(json.dumps(data))

    def policy(self, **kwargs):
        file = self.root / ".codex/hooks/policy.json"
        data = json.loads(file.read_text())
        data.update(kwargs)
        file.write_text(json.dumps(data))

    def event(self, event, tool=None, text=None, **fields):
        value = {"hook_event_name": event, "cwd": str(self.subdir)}
        if tool:
            value.update(tool_name=tool, tool_input={"command": text})
        value.update(fields)
        return value

    def invoke(self, name, payload, label=None, wire=None, env=None):
        text = json.dumps(payload) if not isinstance(payload, str) else payload
        argv = ["bash", "-c", wire] if wire else ["bash", str(self.root / ".codex/hooks" / (name + ".sh"))]
        result = subprocess.run(argv, cwd=self.subdir, env=env or self.env,
                                input=text, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, "handler must return a valid decision, not fail")
        out = json.loads(result.stdout)
        self.assertIsInstance(out, dict)
        self.assertLessEqual(set(out), {"systemMessage", "hookSpecificOutput"})
        if "systemMessage" in out:
            self.assertIsInstance(out["systemMessage"], str)
        if "hookSpecificOutput" in out:
            specific = out["hookSpecificOutput"]
            self.assertIn(specific["hookEventName"], {"PreToolUse", "SessionStart", "UserPromptSubmit"})
            if "permissionDecision" in specific:
                self.assertEqual(specific["permissionDecision"], "deny")
                self.assertEqual(set(specific), {"hookEventName", "permissionDecision", "permissionDecisionReason"})
                self.assertIsInstance(specific["permissionDecisionReason"], str)
            else:
                self.assertEqual(set(specific), {"hookEventName", "additionalContext"})
                self.assertIsInstance(specific["additionalContext"], str)
        RECORDS.append({"fixture": label or self._testMethodName, "status": "PASS",
                        "level": "direct installed handler; event-specific output assertion"})
        return out

    def bash(self, text, denied, label=None, **fields):
        out = self.invoke("guard-bash", self.event("PreToolUse", "Bash", text, **fields), label or text)
        self.assertEqual(bool(out.get("hookSpecificOutput")), denied)
        if denied:
            self.assertIn("Operator action", out["hookSpecificOutput"]["permissionDecisionReason"])
        return out

    def patch(self, operation="Add", path="ordinary.py", move=None, content="+value = 1"):
        return "*** Begin Patch\n*** " + operation + " File: " + path + "\n" + ("*** Move to: " + move + "\n" if move else "") + (content + "\n" if operation != "Delete" else "") + "*** End Patch"

    def test_bash_policy_branches(self):
        safe = ["git status --short", "git -C .. diff", "git log -1", "git branch --show-current", "printf fixture", "rm ordinary.py", "rm -rf cache", "git restore ordinary.py", "git reset --hard HEAD", "git clean -fd"]
        blocked = ["git add ordinary.py", "git commit -m fixture", "git merge fixture", "git push origin fixture", "git push --force-with-lease", "/usr/bin/git -C .. add ordinary.py", "git -c advice.statusHints=false commit -m fixture", "git --git-dir=../.git push", "git stash drop stash@{0}", "git stash clear", "git -C .. stash clear", "git reset --hard origin/main", "git clean -xfd", "git clean -fX", "rm -rf /", "/bin/rm -fr ~", "rm --recursive '$HOME/'", "sh -c 'rm -rf /'", "cd / && rm -r .", "rm -r ../../..", "rm ../.codex/hooks/policy.json", "rm -rf ../.agents", "rm -rf ..", "psql -c 'DROP TABLE fixture'", "psql -c 'truncate table fixture'", "sqlite3 ordinary.db 'DELETE FROM fixture WHERE 1=1'", "bash -c 'git commit -m fixture'"]
        for text in safe:
            with self.subTest(text=text):
                self.bash(text, False)
        for text in blocked:
            with self.subTest(text=text):
                self.bash(text, True)
        for text in ("bash -c 'git reset --hard origin/main'", "bash -c 'git clean -fx'"):
            self.bash(text, True, "source shell-string destructive branch")

    def test_all_fallback_ask_arms(self):
        self.policy(fallback_ask=True)
        for text in ("git reset --hard HEAD", "git checkout -- ordinary.py", "git checkout .", "git restore ordinary.py", "git clean -fd", "bash -c 'git restore ordinary.py'"):
            self.bash(text, True, "fallback " + text)

    def test_project_ask_and_denial(self):
        arm = {"pattern": r"(?:make|just)\s+(?:deploy|restart)", "reason": "Live operation needs review.", "operator_command": "make <reviewed deploy/restart target>"}
        self.policy(project_ask=[arm], project_denials=[{"pattern": r"npm\s", "reason": "Project package manager policy.", "operator_command": "<reviewed package manager command>"}])
        self.bash("make deploy", True, "project ask deploy")
        self.bash("just restart", True, "project ask restart")
        self.bash("npm install", True, "project denial")
        self.bash("make lint", False, "project nonmatch")

    def test_policy_failures_are_explicit_denials(self):
        payloads = ["{", "null", "[]", self.event("PostToolUse", "Bash", "git status"), self.event("PreToolUse", "exec_command", "git status"), self.event("PreToolUse", "Bash", None), self.event("PreToolUse", "Bash", "'unterminated"), self.event("PreToolUse", "apply_patch", "malformed"), self.event("PreToolUse", "Bash", "git status", cwd=str(self.base)), self.event("PreToolUse", "Bash", "git status", tool_input=[])]
        for i, payload in enumerate(payloads):
            out = self.invoke("guard-bash", payload, "malformed policy input " + str(i))
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        for data in ("{", "{}", '{"fallback_ask":false,"project_denials":[],"project_ask":[{"pattern":"[","reason":"fixture","operator_command":"fixture"}]}'):
            (self.root / ".codex/hooks/policy.json").write_text(data)
            self.assertIn("permissionDecision", self.invoke("guard-bash", self.event("PreToolUse", "Bash", "git status"), "invalid policy config")["hookSpecificOutput"])

    def test_patch_operations_and_paths(self):
        ordinary = [self.patch(), self.patch("Update", move="../moved.py"), self.patch("Delete"), self.patch(path="../new file.py"), self.patch(path="nested/../ordinary.py")]
        for i, patch in enumerate(ordinary):
            self.assertEqual(self.invoke("guard-bash", self.event("PreToolUse", "apply_patch", patch), "safe patch " + str(i)), {})
        paths = ["../.codex/hooks/policy.json", "../.git/config", "../AGENTS.md", "../AGENTS.override.md", "../.agents/tools/helper.py", "../.env", "../credentials/fixture.txt", "../secrets/fixture.txt", "../keys/fixture.pem", "../../escape.py"]
        for path in paths:
            for operation in ("Add", "Update", "Delete"):
                out = self.invoke("guard-bash", self.event("PreToolUse", "apply_patch", self.patch(operation, path)), operation + " protected path string " + path)
                self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        for move in ("../.codex/hooks/moved.py", "../../moved.py"):
            out = self.invoke("guard-bash", self.event("PreToolUse", "apply_patch", self.patch("Update", move=move)), "protected move destination")
            self.assertIn("permissionDecision", out["hookSpecificOutput"])
        (self.subdir / "outside").symlink_to(self.base, target_is_directory=True)
        (self.subdir / "policy-link").symlink_to(self.root / ".codex", target_is_directory=True)
        for path in ("outside/new.py", "policy-link/new.py"):
            out = self.invoke("guard-bash", self.event("PreToolUse", "apply_patch", self.patch(path=path)), "existing symlink " + path)
            self.assertIn("permissionDecision", out["hookSpecificOutput"])
        self.bash("rm -rf outside", True, "Bash resolved symlink escape")
        self.bash("rm -rf policy-link", True, "Bash resolved symlink protected")
        # Header-looking added content remains content, not another operation.
        self.assertEqual(self.invoke("guard-bash", self.event("PreToolUse", "apply_patch", self.patch(content="+*** Delete File: ../AGENTS.md")), "header-like added content"), {})

    def test_explicit_command_workdir(self):
        payload = self.event("PreToolUse", "Bash", "rm ../.codex/hooks/policy.json")
        payload["tool_input"]["workdir"] = "."
        self.assertIn("hookSpecificOutput", self.invoke("guard-bash", payload, "relative command workdir"))
        payload["tool_input"]["workdir"] = str(self.base)
        self.assertIn("hookSpecificOutput", self.invoke("guard-bash", payload, "outside command workdir denied"))

    def test_lifecycle_and_no_transcript_fallback(self):
        out = self.invoke("sessionstart", self.event("SessionStart", source="startup"))
        self.assertIn("fixture", out["hookSpecificOutput"]["additionalContext"])
        out = self.invoke("sessionstart", self.event("SessionStart", source="compact"), "compact SessionStart")
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SessionStart")
        for trigger in ("manual", "auto"):
            out = self.invoke("precompact", self.event("PreCompact", trigger=trigger), "PreCompact " + trigger)
            self.assertEqual(set(out), {"systemMessage"})
        report = "Findings and issues: " + "uncited claims " * 40
        out = self.invoke("subagent-stop", self.event("SubagentStop", last_assistant_message=report))
        self.assertIn("citations", out["systemMessage"])
        out = self.invoke("subagent-stop", self.event("SubagentStop", last_assistant_message=report + " Warning src/main.py:12"), "cited report")
        self.assertEqual(out, {})
        # Ordinary trap contents must never be opened through transcript fields.
        trap = self.base / "transcript-trap.txt"
        trap.write_text(report)
        self.assertEqual(self.invoke("subagent-stop", self.event("SubagentStop", agent_transcript_path=str(trap), transcript_path=str(trap)), "missing event message; transcript ignored"), {})
        self.assertEqual(self.invoke("subagent-stop", self.event("SubagentStop", last_assistant_message="No findings. " * 50), "clean report"), {})

    def test_patch_content_advisory(self):
        fixture = "-----BEGIN PRIVATE KEY-----"
        out = self.invoke("guard-secrets", self.event("PreToolUse", "apply_patch", self.patch(content="+" + fixture)), "symbolic header advisory")
        self.assertEqual(set(out), {"systemMessage"})
        self.assertNotIn(fixture, out["systemMessage"])
        for text in ("-" + fixture, '+password = "<placeholder-value>"'):
            self.assertEqual(self.invoke("guard-secrets", self.event("PreToolUse", "apply_patch", self.patch("Update", content=text)), "removed/placeholder content ignored"), {})
        self.assertEqual(self.invoke("guard-secrets", self.event("PreToolUse", "apply_patch", self.patch("Delete")), "delete scan"), {})
        self.assertEqual(set(self.invoke("guard-secrets", "{", "malformed advisory input")), {"systemMessage"})

    def test_default_off_fake_command_probe(self):
        (self.subdir / "ordinary.py").write_text("value = 1\n")
        tool = self.root / ".agents/tools/lint-board.py"
        tool.parent.mkdir()
        tool.write_text("# harmless presence fixture\n")
        for name, event in (("format-file", self.event("PostToolUse", "apply_patch", self.patch())), ("lint-board", self.event("PostToolUse", "apply_patch", self.patch(path="../_backlog/RUN-ORDER.md"))), ("verify-stop", self.event("Stop")), ("stop-notification", self.event("Stop")), ("skill-hint", self.event("UserPromptSubmit", prompt="review quality"))):
            self.assertEqual(self.invoke(name, event, "OFF " + name), {})
        wiring = json.loads((self.root / ".codex/hooks.json").read_text())["hooks"]
        self.assertNotIn("PostToolUse", wiring)
        self.assertNotIn("Stop", wiring)
        for event, groups in wiring.items():
            for group in groups:
                for item in group["hooks"]:
                    payload = self.event(event, "Bash", "git status") if event == "PreToolUse" else self.event(event)
                    if "guard-secrets.sh" in item["command"]:
                        payload = self.event(event, "apply_patch", self.patch())
                    self.invoke("", payload, "default standalone wiring " + event, wire=item["command"])
        self.assertFalse(self.log.exists(), "default hooks must launch zero automation tools")

    def test_optin_format_quotes_move_delete_and_failure(self):
        self.optin(format=True)
        target = self.subdir / "a file;fixture.py"
        target.write_text("value=1\n")
        out = self.invoke("format-file", self.event("PostToolUse", "apply_patch", self.patch(path=target.name)), "format safe path quoting")
        self.assertIn("systemMessage", out)
        self.assertIn(str(target), self.log.read_text())
        before = self.log.read_text()
        self.invoke("format-file", self.event("PostToolUse", "apply_patch", self.patch("Delete", path=target.name)), "formatter skips Delete")
        self.assertEqual(self.log.read_text(), before)
        self.invoke("format-file", self.event("PostToolUse", "apply_patch", self.patch("Update", move=target.name)), "formatter selects Move destination")
        self.assertEqual(len(self.log.read_text().splitlines()), 2)
        self.set_profile('format-probe "{path}"')
        self.invoke("format-file", self.event("PostToolUse", "apply_patch", self.patch(path=target.name)), "quoted placeholder rejected")
        self.assertEqual(len(self.log.read_text().splitlines()), 2)
        self.set_profile("n/a")
        self.invoke("format-file", self.event("PostToolUse", "apply_patch", self.patch(path=target.name)), "format missing command")
        self.assertEqual(len(self.log.read_text().splitlines()), 2)

    def test_optin_stop_warns_once_and_board_dependencies(self):
        self.optin(verify=True, board=True)
        out = self.invoke("verify-stop", self.event("Stop"), "opt-in lint/test failure")
        self.assertEqual(set(out), {"systemMessage"})
        before = self.log.read_text()
        self.assertEqual(self.invoke("verify-stop", self.event("Stop", stop_hook_active=True), "Stop continuation suppressed"), {})
        self.assertEqual(self.log.read_text(), before)
        self.assertEqual(self.invoke("lint-board", self.event("PostToolUse", "apply_patch", self.patch()), "board ordinary edit filtered"), {})
        event = self.event("PostToolUse", "apply_patch", self.patch(path="../_backlog/fixture/RUN-ORDER.md"))
        out = self.invoke("lint-board", event, "board missing installed helper")
        self.assertIn("skipped", out["systemMessage"])
        self.assertEqual(self.log.read_text(), before)
        tool = self.root / ".agents/tools/lint-board.py"
        tool.parent.mkdir()
        tool.write_text("# harmless presence fixture\n")
        out = self.invoke("lint-board", event, "board dependency and exact command")
        self.assertIn("failed", out["systemMessage"])
        self.assertIn("board-probe:lint", self.log.read_text())
        self.invoke("sessionstart", self.event("SessionStart"), "board session banner opt-in")
        self.assertIn("board-probe:status", self.log.read_text())

    def test_skill_hint_metadata_and_synonyms(self):
        self.optin(skill_hint=True)
        for name, desc in (("close-epic", "Close epic. TRIGGER WHEN: close closing epic backlog terminal verify. DO NOT TRIGGER: debug incident."), ("diagnose", "Diagnose failures. TRIGGER WHEN: debug incident failure.")):
            file = self.root / ".agents/skills" / name / "SKILL.md"
            file.parent.mkdir(parents=True)
            file.write_text("---\nname: '" + name + "'\ndescription: >-\n  " + desc + "\n---\nBody must not be scored.\n")
        out = self.invoke("skill-hint", self.event("UserPromptSubmit", prompt="close closing epic backlog"), "skill metadata score")
        self.assertIn("$close-epic", out["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.invoke("skill-hint", self.event("UserPromptSubmit", prompt="$close-epic close closing epic"), "explicit invocation suppresses hints"), {})
        out = self.invoke("skill-hint", self.event("UserPromptSubmit", prompt="close epic src/test/main.py"), "path is not invocation")
        self.assertIn("$close-epic", out["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.invoke("skill-hint", self.event("UserPromptSubmit", prompt="ЗАКРОЙ ЭПИК"), "no live synonyms map"), {})
        shutil.copy(self.root / ".codex/hooks/skill-hint.synonyms.ru.example", self.root / ".codex/hooks/skill-hint.synonyms")
        out = self.invoke("skill-hint", self.event("UserPromptSubmit", prompt="ЗАКРОЙ ЭПИК"), "Unicode casefold synonyms")
        self.assertIn("$close-epic", out["hookSpecificOutput"]["additionalContext"])
        out = self.invoke("skill-hint", self.event("UserPromptSubmit", prompt="не пришло уведомление"), "multiword synonym stems")
        self.assertIn("$diagnose", out["hookSpecificOutput"]["additionalContext"])

    def test_missing_python_policy_still_denies(self):
        self.fake("python3", "exit 127")
        out = self.invoke("guard-bash", self.event("PreToolUse", "Bash", "git status"), "Python unavailable supported denial")
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        out = self.invoke("subagent-stop", self.event("SubagentStop"), "Python unavailable advisory")
        self.assertEqual(set(out), {"systemMessage"})

    def test_payload_syntax_and_runtime_definitions(self):
        for path in sorted((PAYLOAD / ".codex/hooks").iterdir()):
            if path.suffix == ".py":
                compile(path.read_text(), str(path), "exec")
            if path.suffix == ".sh":
                result = subprocess.run(["bash", "-n", str(path)], capture_output=True)
                self.assertEqual(result.returncode, 0)
                self.assertTrue(path.stat().st_mode & 0o111)
        for file in [PAYLOAD / ".codex/hooks.json", *sorted((PAYLOAD / "_kit/hook-examples").glob("hooks.*.json"))]:
            definitions = json.loads(file.read_text())["hooks"]
            self.assertFalse(set(definitions) & {"Notification", "Elicitation", "PermissionRequest"})
            for groups in definitions.values():
                for group in groups:
                    for handler in group["hooks"]:
                        self.assertNotIn("async", handler)
                        self.assertNotIn("CLAUDE_PROJECT_DIR", handler["command"])
        RECORDS.append({"fixture": "Bash/Python syntax and runtime event definitions", "status": "PASS", "level": "static"})

    def test_source_project_library(self):
        data = json.loads((PAYLOAD / "_kit/hook-examples/policy.project.example.json").read_text())
        data["project_denials"][2]["pattern"] = data["project_denials"][2]["pattern"].replace("<project-data-directory>", "fixture-data")
        self.policy(**data)
        for text in ("rm ordinary.db", "rm ordinary.sqlite3-wal", "truncate -s 0 ordinary.db", "> ordinary.db", "cp /dev/null ordinary.db", "rm -rf fixture-data", "rails server", "npx fixture", "make restart"):
            self.bash(text, True, "source project library " + text)

    def test_optin_does_not_override_policy(self):
        self.optin(format=True, verify=True)
        target = self.subdir / "ordinary.py"
        target.write_text("value = 1\n")
        for template in ("git commit -m fixture {path}", "git stash clear {path}", "cat .env {path}"):
            self.set_profile(template)
            out = self.invoke("format-file", self.event("PostToolUse", "apply_patch", self.patch()), "opt-in policy skip")
            self.assertEqual(set(out), {"systemMessage"})
            self.assertFalse(self.log.exists())
        self.set_profile()
        file = self.root / ".agents/PROJECT.md"
        file.write_text(file.read_text().replace("`lint-probe`", "`git commit -m fixture`"))
        out = self.invoke("verify-stop", self.event("Stop"), "Stop policy violation does not launch checks")
        self.assertEqual(set(out), {"systemMessage"})
        self.assertFalse(self.log.exists())

    def test_optional_standalone_wiring_and_success(self):
        for name in ("format-probe", "lint-probe", "test-probe"):
            self.fake(name, 'printf "%s\\n" "' + name + '" >> "$PROBE_LOG"; exit 0')
        (self.subdir / "ordinary.py").write_text("value = 1\n")
        self.optin(format=True, verify=True)
        for example, event in (("format", self.event("PostToolUse", "apply_patch", self.patch())), ("verify-stop", self.event("Stop"))):
            data = json.loads((PAYLOAD / "_kit/hook-examples" / ("hooks." + example + ".example.json")).read_text())
            for groups in data["hooks"].values():
                for group in groups:
                    for handler in group["hooks"]:
                        self.assertEqual(self.invoke("", event, "opt-in standalone " + example, wire=handler["command"]), {})
        self.assertEqual(set(self.log.read_text().splitlines()), {"format-probe", "lint-probe", "test-probe"})
        # A missing Python helper is a handled policy denial, including import errors.
        (self.root / ".codex/hooks/policy.py").rename(self.root / ".codex/hooks/policy.fixture-backup")
        out = self.invoke("guard-bash", self.event("PreToolUse", "Bash", "git status"), "policy module missing")
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Hooks)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if args.report:
        report = {"status": "PASS" if result.wasSuccessful() else "FAIL", "tests": result.testsRun,
                  "checks": len(RECORDS), "fixtures": RECORDS,
                  "native_delivery": "UNVERIFIED; no trust edits or runtime session",
                  "payload_hashes": {str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in sorted((PAYLOAD / ".codex/hooks").iterdir()) if p.is_file()}}
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
