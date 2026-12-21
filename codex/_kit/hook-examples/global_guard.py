"""Personal native-hook adapter; shared operation checks without command execution."""

import json
from pathlib import Path
import sys

from request_policy import check_shell, patch_reason


def main(tool="Bash"):
    try:
        event = json.load(sys.stdin)
        cwd = Path(event["cwd"])
        text = event["tool_input"]["command"]
        if not cwd.is_absolute() or not isinstance(text, str):
            raise ValueError("invalid hook input")
        root = cwd.resolve()
        for parent in (root, *root.parents):
            if (parent / ".git").exists():
                root = parent
                break
        workdir = event["tool_input"].get("workdir", event["tool_input"].get("cwd"))
        if workdir is not None:
            if not isinstance(workdir, str):
                raise ValueError("invalid workdir")
            cwd = (cwd / workdir).resolve()
        check = patch_reason if tool == "apply_patch" else check_shell
        reason = check(text, cwd, root, {})
    except (KeyError, TypeError, ValueError, OSError, RuntimeError):
        reason = "Operation guard input could not be validated."
    result = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
              "permissionDecisionReason": reason}} if reason else {}
    sys.stdout.write(json.dumps(result) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
