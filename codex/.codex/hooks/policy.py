"""Conservative guardrail over request strings; not a shell security boundary."""

import json
import re
import shlex
from pathlib import Path

from common import ROOT, command, cwd, deny, patch_changes, protected, resolve_path


def config():
    data = json.loads((ROOT / ".codex/hooks/policy.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("fallback_ask"), bool):
        raise ValueError("invalid policy")
    for key in ("project_denials", "project_ask"):
        if not isinstance(data.get(key), list):
            raise ValueError("policy arms must be arrays")
        for arm in data[key]:
            if (not isinstance(arm, dict) or not all(isinstance(arm.get(k), str) and arm[k]
                    for k in ("pattern", "reason", "operator_command"))):
                raise ValueError("incomplete policy arm")
            re.compile(arm["pattern"])
    return data


def git_calls(tokens):
    """Handle executable paths and common Git global options without invoking Git."""
    takes_value = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env"}
    for index, word in enumerate(tokens):
        if Path(word).name != "git":
            continue
        rest = tokens[index + 1:]
        while rest and rest[0].startswith("-"):
            if rest[0] in takes_value:
                if len(rest) < 2:
                    raise ValueError("incomplete Git option")
                rest = rest[2:]
            else:
                rest = rest[1:]
        yield rest


def bash_guard(text, base, data):
    # Includes strings passed to shell wrappers. False positives stay documented.
    sql = r"DROP\s+(TABLE|DATABASE)|TRUNCATE\s+TABLE|DELETE\s+FROM.*WHERE\s+(1\s*=\s*1|true)"
    if re.search(sql, text, re.I | re.S):
        return deny("Destructive SQL is prohibited.", "<reviewed database command>")
    if (re.search(r"(?:^|[^\w])rm(?:\s|$)", text)
            and re.search(r"(?:^|\s)(?:-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)\b", text)
            and re.search(r"(?:^|\s)(?:/|/\*|~/?|~/\*|\$HOME/?|\$HOME/\*)(?:\s|$|['\"])", text)):
        return deny("Recursive deletion of a root/home path appears in a shell request.", "<reviewed deletion command>")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=";&|()<>\n")
    lexer.whitespace_split = True
    tokens = list(lexer)
    for rest in git_calls(tokens):
        if not rest:
            continue
        verb = rest[0]
        if verb in {"add", "commit", "merge", "push"}:
            return deny("VCS/code-publish policy is suggest-only.", "git " + verb + " <reviewed arguments>")
        if verb == "reset" and "--hard" in rest and any(t.startswith("origin/") for t in rest):
            return deny("Hard reset to a remote ref discards local work.", "git reset --hard <reviewed ref>")
        if verb == "clean" and any(re.fullmatch(r"-[a-zA-Z]*[xX][a-zA-Z]*", t) for t in rest[1:]):
            return deny("git clean -x/-X deletes gitignored state.", "git clean <reviewed arguments>")
        if verb == "stash" and len(rest) > 1 and rest[1].lower() in {"drop", "clear"}:
            operator = "git stash clear" if rest[1].lower() == "clear" else "git stash drop <reviewed stash>"
            return deny("Stash deletion requires an operator action.", operator)
        if data["fallback_ask"] and (verb in {"restore", "clean"}
                or verb == "reset" and "--hard" in rest
                or verb == "checkout" and any(t in {"--", "."} for t in rest[1:])):
            return deny("Source fallback ask arm requires an operator action.", "git " + verb + " <reviewed arguments>")
    # Retain the source's broad substring coverage of shell -c/eval strings.
    if re.search(r"\bgit\s+(add|commit|merge|push)\b", text):
        return deny("VCS/code-publish request appears inside a shell string.", "git <reviewed operator command>")
    if re.search(r"\bgit\s+stash\s+(drop|clear)\b", text, re.I):
        return deny("Stash deletion inside a shell string requires an operator action.", "git stash <reviewed drop/clear command>")
    if re.search(r"\bgit\s+reset\s+--hard\s+origin/", text):
        return deny("Hard reset to a remote ref appears inside a shell string.", "git reset --hard <reviewed ref>")
    if re.search(r"\bgit\s+clean\b", text) and re.search(r"(?:^|\s)-[a-zA-Z]*[xX]", text):
        return deny("git clean -x/-X appears inside a shell string.", "git clean <reviewed arguments>")
    if data["fallback_ask"] and re.search(r"\bgit\s+(?:reset\s+--hard|checkout\s+(?:--|\.)|restore\b|clean\b)", text, re.I):
        return deny("Source fallback ask arm appears in a shell string.", "git <reviewed destructive command>")
    current = base
    for i, word in enumerate(tokens):
        if word == "cd" and i + 1 < len(tokens):
            value = tokens[i + 1]
            if not any(c in value for c in "$~`"):
                current = resolve_path(value, current)[1]
        if Path(word).name != "rm":
            continue
        tail = []
        for token in tokens[i + 1:]:
            if token and all(c in ";&|()<>\n" for c in token):
                break
            tail.append(token)
        recursive = any(t == "--recursive" or re.fullmatch(r"-[a-zA-Z]*[rR][a-zA-Z]*", t) for t in tail)
        for value in tail:
            if value.startswith("-"):
                continue
            if recursive and value in {"/", "/*", "~", "~/", "~/*", "$HOME", "$HOME/", "$HOME/*", "${HOME}", "${HOME}/"}:
                return deny("Recursive deletion of a root/home path is prohibited.", "<reviewed deletion command>")
            if not any(c in value for c in "$~`*"):
                lexical, resolved = resolve_path(value, current)
                if recursive and resolved == Path("/"):
                    return deny("Recursive deletion resolves to filesystem root.", "<reviewed deletion command>")
                if protected(lexical) or protected(resolved) or resolved in {ROOT, ROOT / ".agents"}:
                    return deny("Deletion touches a protected or outside-workspace path.", "<reviewed deletion command>")
    for key in ("project_denials", "project_ask"):
        for arm in data[key]:
            if re.search(arm["pattern"], text):
                return deny(arm["reason"], arm["operator_command"])
    return {}


def guard(payload):
    if payload.get("hook_event_name") != "PreToolUse":
        raise ValueError("wrong policy event")
    base, text, data = cwd(payload), command(payload), config()
    tool = payload.get("tool_name")
    if tool == "Bash":
        # Some hosts retain an explicit command workdir; otherwise event cwd is canonical.
        workdir = payload["tool_input"].get("workdir", payload["tool_input"].get("cwd"))
        if workdir is not None:
            if not isinstance(workdir, str):
                raise ValueError("invalid command workdir")
            base = cwd({"cwd": str(resolve_path(workdir, base)[1])})
        return bash_guard(text, base, data)
    if tool != "apply_patch":
        raise ValueError("unsupported policy tool")
    for change in patch_changes(text):
        for value in (change["path"], change["move"]):
            if value is None:
                continue
            lexical, resolved = resolve_path(value, base)
            if protected(lexical) or protected(resolved):
                return deny("Patch " + change["operation"] + "/Move touches a protected or outside-workspace path.",
                            "<reviewed edit through the operator's editor>")
    return {}
