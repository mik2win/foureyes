"""Installed hook helpers. Python 3.9+ standard library; no transcript reads."""

import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def emit(value):
    print(json.dumps(value, ensure_ascii=False))


def warning(message):
    return {"systemMessage": message}


def context(event, message):
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}


def deny(reason, operator=None):
    if operator:
        reason += " Operator action (run separately after review): " + operator
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
            "permissionDecision": "deny", "permissionDecisionReason": reason}}


def inside(path):
    try:
        path.relative_to(ROOT)
        return True
    except ValueError:
        return False


def cwd(payload):
    value = payload.get("cwd")
    if not isinstance(value, str) or not Path(value).is_absolute():
        raise ValueError("absolute event cwd required")
    path = Path(value).resolve()
    if not inside(path) or not path.is_dir():
        raise ValueError("event cwd outside installed root")
    return path


def command(payload):
    value = payload.get("tool_input", {}).get("command")
    if not isinstance(value, str) or not value.strip():
        raise ValueError("canonical tool_input.command required")
    return value


def secret_path(path):
    # Names only; never read any of these files. Align with S03 profile denials.
    for part in path.parts:
        lower = part.lower()
        if (lower == ".env" or lower.startswith(".env.")
                or lower in {"secrets", ".secrets", ".ssh", ".aws", "id_rsa", "id_ed25519"}
                or lower.startswith("credentials")
                or lower.endswith((".pem", ".key", ".p12", ".pfx"))):
            return True
    return False


def protected(path):
    if secret_path(path):
        return True
    if not inside(path):
        return True
    parts = path.relative_to(ROOT).parts
    return (bool(parts) and parts[0] in {".git", ".codex"}
            or parts in {("AGENTS.md",), ("AGENTS.override.md",)}
            or len(parts) >= 2 and parts[0] == ".agents"
            and parts[1] in {"skills", "rules", "docs", "schemas", "tools"})


def resolve_path(value, base):
    if not value or "\x00" in value or "\n" in value:
        raise ValueError("invalid patch path")
    path = Path(value)
    # Check both lexical and resolved paths: a symlink must not hide a protected name.
    lexical = path if path.is_absolute() else base / path
    return lexical, lexical.resolve()


def patch_changes(text):
    """Parse file operation headers, never treat added file content as headers."""
    lines = text.splitlines()
    if not lines or lines[0] != "*** Begin Patch" or lines[-1] != "*** End Patch":
        raise ValueError("patch envelope required")
    changes, active = [], None
    for line in lines[1:-1]:
        match = re.fullmatch(r"\*\*\* (Add|Update|Delete) File: (.+)", line)
        if match:
            active = {"operation": match[1], "path": match[2], "move": None, "added": []}
            changes.append(active)
        elif line.startswith("*** Move to: "):
            if active is None or active["operation"] != "Update" or active["move"]:
                raise ValueError("move requires one update")
            active["move"] = line[len("*** Move to: "):]
        elif line.startswith("***") and line != "*** End of File":
            raise ValueError("unknown patch header")
        elif active is None:
            raise ValueError("patch content without file operation")
        elif line.startswith("+"):
            active["added"].append(line[1:])
    if not changes:
        raise ValueError("empty patch")
    return changes


def run(argv, base=ROOT, timeout=5, input_text=None):
    return subprocess.run(argv, cwd=base, input=input_text, capture_output=True,
                          text=True, timeout=timeout)


def git(*args):
    result = run(["git", "-C", str(ROOT), *args])
    return result.stdout.strip() if result.returncode == 0 else ""


def settings():
    data = json.loads((ROOT / ".codex/hooks/automation.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("automation object required")
    return data


def enabled(data, name):
    return data.get(name) is True


def project_commands():
    file = ROOT / ".agents/PROJECT.md"
    if file.is_symlink() or not inside(file.resolve()):
        raise ValueError("profile must be local")
    text = file.read_text(encoding="utf-8")
    section = re.search(r"(?ms)^## Commands\s*\n(.*?)(?=^## |\Z)", text)
    found = {}
    for line in (section[1].splitlines() if section else []):
        row = re.fullmatch(r"\|\s*([^|]+?)\s*\|\s*`([^`]+)`\s*\|", line.strip())
        if row and row[2] != "n/a" and not re.search(r"<[^>]+>", row[2]):
            key = row[1].strip().strip("`")
            if key in found:
                raise ValueError("ambiguous command key")
            found[key] = row[2]
    return found
