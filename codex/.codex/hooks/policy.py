"""Native hook adapter; operation inspection never grants sandbox permissions."""

import json
import re
from pathlib import Path

from common import ROOT, command, cwd, deny
from request_policy import check_shell, patch_reason


def config():
    data = json.loads((ROOT / ".codex/hooks/policy.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) - {"command_denials", "operator_make_targets", "protected_data"}:
        raise ValueError("invalid operation policy")
    for key in ("command_denials", "operator_make_targets", "protected_data"):
        if not isinstance(data.get(key), list):
            raise ValueError("policy arrays required")
    for arm in data["command_denials"]:
        if not isinstance(arm, dict) or set(arm) != {"pattern", "reason"}:
            raise ValueError("invalid command denial")
        if not all(isinstance(arm[k], str) and arm[k] for k in arm):
            raise ValueError("nonempty command denial required")
        re.compile(arm["pattern"])
    if not all(isinstance(x, str) and x for x in data["operator_make_targets"]):
        raise ValueError("invalid operator target")
    for value in data["protected_data"]:
        if not isinstance(value, str) or Path(value).is_absolute() or any(x in {"", ".", ".."} for x in value.split("/")):
            raise ValueError("protected data must be project-relative")
    return data


def bash_guard(text, base, data):
    reason = check_shell(text, base, ROOT, data)
    return deny(reason) if reason else {}


def guard(payload):
    if payload.get("hook_event_name") != "PreToolUse":
        raise ValueError("wrong policy event")
    base, text, data = cwd(payload), command(payload), config()
    if payload.get("tool_name") == "Bash":
        workdir = payload["tool_input"].get("workdir", payload["tool_input"].get("cwd"))
        if workdir is not None:
            if not isinstance(workdir, str):
                raise ValueError("invalid command workdir")
            candidate = Path(workdir)
            # cwd() re-validates that the command workdir stays inside the installed root.
            base = cwd({"cwd": str(candidate if candidate.is_absolute() else base / candidate)})
        return bash_guard(text, base, data)
    if payload.get("tool_name") != "apply_patch":
        raise ValueError("unsupported policy tool")
    reason = patch_reason(text, base, ROOT, data)
    return deny(reason) if reason else {}
