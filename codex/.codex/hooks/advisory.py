"""Warn-only lifecycle, patch scan and explicitly opted-in project commands."""

import re
import shlex
import sys
from pathlib import Path

from common import (ROOT, command, context, cwd, enabled, git, inside, patch_changes,
                    project_commands, protected, resolve_path, run, secret_path, settings, warning)
from skill_hint import hint


EVENTS = {"sessionstart": "SessionStart", "precompact": "PreCompact",
          "subagent-stop": "SubagentStop", "guard-secrets": "PreToolUse",
          "skill-hint": "UserPromptSubmit", "format-file": "PostToolUse",
          "lint-board": "PostToolUse", "verify-stop": "Stop", "stop-notification": "Stop"}


def validate_automation(text):
    from policy import bash_guard, config
    if bash_guard(text, ROOT, config()) or any(secret_path(Path(word)) for word in shlex.split(text)):
        raise ValueError("automation command violates project policy")


def shell_command(text, timeout):
    # Only exact, explicitly opted-in profile commands. Never expose command output/tokens.
    validate_automation(text)
    return run(["bash", "-c", text], timeout=timeout).returncode


def board(settings, paths=None):
    tool = ROOT / ".agents/tools/lint-board.py"
    if not tool.is_file() or tool.is_symlink() or not inside(tool.resolve()):
        return "Board opt-in has no installed .agents/tools/lint-board.py; check skipped."
    # Use the installed provider-aware report CLI, not the Claude hook schema.
    commands = project_commands()
    if "board:status" not in commands or "board:lint" not in commands:
        return "Board opt-in needs exact board:status and board:lint profile commands; check skipped."
    selected = commands["board:status" if paths is None else "board:lint"]
    validate_automation(selected)
    result = run(["bash", "-c", selected], timeout=int(settings.get("timeout_seconds", 30)))
    # Output is a trusted local report, bounded. Command failures reveal no captured output.
    return "Board command failed (advisory)." if result.returncode else result.stdout.strip()[:2000]


def changed_paths(payload):
    if payload.get("tool_name") != "apply_patch":
        return []
    base = cwd(payload)
    paths = []
    for change in patch_changes(command(payload)):
        # Delete has no format target; a move's destination is the surviving file.
        value = change["move"] or change["path"]
        lexical, resolved = resolve_path(value, base)
        if not protected(lexical) and not protected(resolved):
            paths.append((change["operation"], resolved))
    return paths


def handle(name, payload):
    if payload.get("hook_event_name") != EVENTS[name]:
        return {}
    cwd(payload)
    if name == "guard-secrets":
        if payload.get("tool_name") != "apply_patch":
            return {}
        added = "\n".join("\n".join(c["added"]) for c in patch_changes(command(payload)))
        patterns = {
            "private-key header": r"-----BEGIN ([A-Z ]+ )?PRIVATE KEY-----",
            "AWS access key id": r"AKIA[0-9A-Z]{16}",
            "GitHub personal token": r"\bghp_[0-9A-Za-z]{36}\b",
            "GitHub fine-grained token": r"\bgithub_pat_[0-9A-Za-z_]{22,}\b",
            "Slack token": r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b",
            "Stripe live key": r"\bsk_live_[0-9A-Za-z]{16,}\b",
            "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
            "JWT": r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
        }
        hits = [label for label, pattern in patterns.items() if re.search(pattern, added, re.I)]
        for line in added.splitlines():
            if re.search(r"(api[_-]?key|secret|token|password|passwd|client[_-]?secret)\s*[:=]\s*[\"'][^\"'\s]{16,}[\"']", line, re.I) and not re.search(r"process\.env|os\.environ|ENV\[|getenv|<[^>]+>|\$\{|example|dummy|changeme|placeholder|redacted|xxxx|\*\*\*\*", line, re.I):
                hits.append("hardcoded credential assignment")
                break
        return warning("Possible secret in added patch content: " + ", ".join(hits) + ". Review before keeping it; scan is advisory.") if hits else {}
    if name == "subagent-stop":
        message = payload.get("last_assistant_message")
        if (not isinstance(message, str) or len(message) < 400
                or not re.search(r"finding|critical|warning|issue|verdict|violation", message, re.I)
                or re.search(r"\bno findings\b", message, re.I)):
            return {}
        missing = []
        if not re.search(r"[A-Za-z0-9_./-]+\.[A-Za-z]{1,4}:\d+", message):
            missing.append("path:line citations")
        if not re.search(r"critical|warning|suggestion|CONFIRMED|REFUTED|STALE|SOUND|SHORTCUT|HACK|severity", message, re.I):
            missing.append("severity markers")
        return warning("Finding Contract (advisory): missing " + " and ".join(missing) + "; spot-check claims before acting.") if missing else {}
    if name == "precompact":
        return warning("Before compaction, preserve the active plan path/current step, changed files, check results and open decisions in the authorized plan or durable handoff. Use $handoff when installed. This reminder does not save state or reinject context.")
    data = settings()
    if name == "skill-hint":
        return hint(payload, data) if enabled(data, "skill_hint") else {}
    if name == "sessionstart":
        runtime = ROOT / ".agents/.runtime"
        if not inside(runtime.resolve()):
            return warning("Runtime scratch resolves outside the project; start hook skipped.")
        (runtime / "tmp").mkdir(parents=True, exist_ok=True)
        branch = git("branch", "--show-current")
        message = ""
        if branch:
            message = "Branch: " + branch + "."
            recent = git("log", "--oneline", "-1")
            if recent:
                message += " Last commit: " + recent[:200] + "."
            stat = git("diff", "--stat", "HEAD").splitlines()
            if stat:
                message += " Uncommitted: " + stat[-1] + "."
            ahead = git("rev-list", "--count", "@{u}..HEAD")
            if ahead.isdigit() and int(ahead):
                message += " Unpushed: " + ahead + " commit(s)."
        if enabled(data, "board"):
            message += "\n" + board(data)
        return context("SessionStart", message.strip()) if message.strip() else {}
    if name == "format-file":
        if not enabled(data, "format"):
            return {}
        template = project_commands().get("format", "")
        if template.count("{path}") != 1:
            return warning("Format opt-in needs an exact format command with unquoted {path}; skipped.")
        # Reject a quoted placeholder; inserting a shell-quoted path inside quotes is unsafe.
        if re.search(r"['\"][^\n]*\{path\}", template):
            return warning("Format {path} must be unquoted; skipped.")
        failed = False
        for operation, path in changed_paths(payload):
            if operation != "Delete" and path.is_file():
                failed |= shell_command(template.replace("{path}", shlex.quote(str(path))), int(data.get("timeout_seconds", 30))) != 0
        return warning("Formatter failed (advisory); inspect with the exact profile command.") if failed else {}
    if name == "lint-board":
        if not enabled(data, "board"):
            return {}
        paths = changed_paths(payload)
        if not any(path.name == "RUN-ORDER.md" or any(part in {"_backlog", "backlog", "plans"} for part in path.relative_to(ROOT).parts) for _, path in paths):
            return {}
        message = board(data, paths)
        return warning(message) if message else {}
    if name == "verify-stop":
        if not enabled(data, "verify") or payload.get("stop_hook_active") is True:
            return {}
        commands = project_commands()
        if not git("status", "--porcelain"):
            return {}
        failed = []
        for key in ("lint", "test:targeted"):
            if key in commands and shell_command(commands[key], int(data.get("timeout_seconds", 30))) != 0:
                failed.append(key)
        return warning("Post-turn checks failed (advisory): " + ", ".join(failed) + ". Inspect with the profile commands.") if failed else {}
    if name == "stop-notification":
        if not enabled(data, "stop_notification") or payload.get("stop_hook_active") is True:
            return {}
        if sys.platform != "darwin":
            return warning("Stop notification is macOS-only; skipped.")
        run(["osascript", "-e", 'display notification "Task completed" with title "FourEyes"'], timeout=5)
    return {}
