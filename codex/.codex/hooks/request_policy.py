"""Operation guardrails over visible requests; the OS sandbox owns filesystem isolation."""

import ast
from pathlib import Path
import re
import shlex

from shell_input import expanded_variables, invocations, split_heredocs, unwrap


READ_ONLY_GIT = {
    "status", "diff", "log", "show", "blame", "ls-files", "ls-tree", "rev-parse",
    "rev-list", "merge-base", "check-ignore", "check-attr", "describe", "shortlog",
    "name-rev", "for-each-ref", "cat-file", "show-ref", "version", "help",
}
PUBLIC_ENV = {"PORT", "RAILS_ENV", "RACK_ENV", "TEST_ENV_NUMBER", "RUBYOPT",
              "RBENV_VERSION", "RBENV_DIR", "RBENV_ROOT", "PATH", "HOME", "PWD",
              "HYPOTHESIS_PROFILE", "NUMBA_DISABLE_JIT", "UV_CACHE_DIR", "CI",
              "TMPDIR", "TMPPREFIX", "TMP", "TEMP", "YARN_CACHE_FOLDER", "VITEST_CACHE_DIR"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
READERS = {"cat", "head", "tail", "sed", "awk", "rg", "grep", "find", "less", "more"}


def secret_path(path):
    if re.fullmatch(r"/proc/(?:self|\d+)/environ", str(path)):
        return True
    parts = Path(path).parts
    for index, part in enumerate(parts):
        lower = part.lower()
        if lower.startswith("credentials") and index < len(parts) - 1:
            return True  # Any credentials* directory, matching the sandbox deny.
        if (lower == ".env" or lower.startswith(".env.")
                or lower in {"secrets", ".secrets", ".ssh", ".aws", "id_rsa", "id_ed25519", ".npmrc"}
                or lower == "credentials"
                or lower.startswith("credentials") and not Path(part).suffix
                or re.fullmatch(r"credentials[^/]*\.(?:json|ya?ml|toml|ini|xml|csv|txt|enc)", lower)
                or lower.endswith((".pem", ".key", ".p12", ".pfx"))):
            return True
    return False


def resolve(value, cwd):
    value = value.replace("${PWD}", str(cwd)).replace("$PWD", str(cwd))
    value = value.replace("${HOME}", str(Path.home())).replace("$HOME", str(Path.home()))
    if any(c in value for c in "$`*?[]{}\x00\n"):
        raise ValueError("dynamic mutation target")
    path = Path(value).expanduser()
    lexical = path if path.is_absolute() else cwd / path
    return lexical, lexical.resolve()


def mutation_reason(value, cwd, root, config):
    try:
        lexical, target = resolve(value, cwd)
    except (ValueError, OSError, RuntimeError):
        return "Mutation target is dynamic or unresolved; use an exact task-owned path."
    for path in (lexical, target):
        if secret_path(path):
            return "Secret-file mutation requires explicit target-scoped operator action."
        if re.search(r"\.(?:db|sqlite3?)(?:-wal|-shm)?$", path.name, re.I):
            return "Direct database-file mutation is prohibited."
        if path == root or root not in path.parents:
            return "Mutation outside the project, or of the project root, is prohibited."
        if ".git" in path.relative_to(root).parts:
            return "Git metadata mutation is operator-only."
        for name in config.get("protected_data", []):
            protected = root / name
            if path == protected or protected in path.parents:
                return "Mutation of preserved project data is prohibited."
    return None


def patch_reason(text, cwd, root, config):
    if not text.startswith("*** Begin Patch\n") or not text.rstrip().endswith("*** End Patch"):
        return "Unrecognized patch envelope; policy cannot inspect targets."
    paths = re.findall(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", text, re.M)
    if not paths:
        return "Patch has no inspectable file targets."
    return next((reason for path in paths
                 if (reason := mutation_reason(path, cwd, root, config))), None)


def git_reason(argv):
    words = list(argv[1:])
    while words and words[0].startswith("-"):
        option = words.pop(0)
        if option in {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env"}:
            if not words:
                return "Incomplete Git option."
            words.pop(0)
    if not words:
        return None
    verb, rest = words[0], words[1:]
    if verb == "hash-object":
        if any(re.fullmatch(r"-[^-]*w[^-]*", value) for value in rest):
            return "Git object writes are operator-only; omit -w for read-only hashing."
        if any(secret_path(value) for value in rest if not value.startswith("-")):
            return "Direct secret-file hashing is prohibited."
        return None
    if verb in READ_ONLY_GIT:
        if verb == "diff" and any(x == "--output" or x.startswith("--output=") for x in rest):
            return "Git output-file writes require the operator."
        return None
    if verb == "branch" and (not rest or all(x in {"-a", "--all", "-r", "--remotes", "-v", "-vv", "--show-current", "--list", "-l"} for x in rest)):
        return None
    if verb == "remote" and (not rest or rest == ["-v"] or rest[0] in {"get-url"}):
        return None
    if verb == "config" and any(x in {"--get", "--get-all", "--get-regexp", "--list", "-l"} for x in rest):
        return None
    if verb == "stash" and rest and rest[0] in {"list", "show"}:
        return None
    return "Git mutation or an unknown Git alias is operator-only; provide the command as text."


def reader_paths(argv):
    name = Path(argv[0]).name
    if name == "find":
        for value in argv[1:]:
            if value.startswith("-"):
                break
            yield value
        return
    pattern_pending = name in {"rg", "grep", "sed", "awk"} and "--files" not in argv
    skip = False
    file_next = False
    for value in argv[1:]:
        if file_next:
            yield value
            file_next = False
            continue
        if skip:
            skip = False
            continue
        if value in {"-f", "--file"}:
            file_next, pattern_pending = True, False
        elif value.startswith("--file="):
            yield value.split("=", 1)[1]
            pattern_pending = False
        elif value in {"-g", "--glob", "--iglob", "-t", "--type", "-T", "--type-not", "--exclude", "--exclude-dir", "--include"}:
            skip = True
        elif value in {"-e", "--regexp", "--expression"}:
            skip, pattern_pending = True, False
        elif value.startswith("-"):
            continue
        elif pattern_pending:
            pattern_pending = False
        else:
            yield value


def python_reason(code, cwd, root, config, depth):
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None  # Syntax errors belong to the interpreter, not a guessed policy decision.
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        function = ast.unparse(node.func) if hasattr(ast, "unparse") else ""
        if function in {"os.system", "subprocess.run", "subprocess.call", "subprocess.check_call", "subprocess.check_output", "subprocess.Popen"} and node.args:
            try:
                argument = ast.literal_eval(node.args[0])
            except (ValueError, TypeError):
                continue  # Dynamic execution remains confined by the sandbox.
            shell = any(k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value for k in node.keywords)
            if isinstance(argument, str) and (shell or function == "os.system"):
                reason = check_shell(argument, cwd, root, config, depth + 1)
            elif isinstance(argument, (list, tuple)) and all(isinstance(x, str) for x in argument):
                reason = check_shell(shlex.join(argument), cwd, root, config, depth + 1)
            else:
                reason = None
            if reason:
                return reason
        if function in {"os.getenv", "os.environ.get", "os.environ.__getitem__"}:
            key = node.args[0].value if node.args and isinstance(node.args[0], ast.Constant) else None
            if key not in PUBLIC_ENV:
                return "Direct inspection of non-public environment values is prohibited."
        if function in {"open", "Path", "pathlib.Path"} and node.args and isinstance(node.args[0], ast.Constant):
            if isinstance(node.args[0].value, str) and secret_path(node.args[0].value):
                return "Direct secret-file inspection is prohibited."
        if function in {"os.remove", "os.unlink", "os.rmdir", "shutil.rmtree"} and node.args:
            value = node.args[0].value if isinstance(node.args[0], ast.Constant) else "$dynamic"
            reason = mutation_reason(str(value), cwd, root, config)
            if reason:
                return reason
        elif isinstance(node.func, ast.Attribute) and node.func.attr in {"unlink", "rmdir"}:
            owner = node.func.value
            value = owner.args[0].value if isinstance(owner, ast.Call) and owner.args and isinstance(owner.args[0], ast.Constant) else "$dynamic"
            reason = mutation_reason(str(value), cwd, root, config)
            if reason:
                return reason
        if isinstance(node.func, ast.Attribute) and node.func.attr in {"execute", "executescript"} and node.args:
            if isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str) and re.search(r"\b(?:DROP\s+(?:TABLE|DATABASE)|TRUNCATE\s+TABLE)\b", node.args[0].value, re.I):
                return "Destructive SQL execution is operator-only."
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and ast.unparse(node.value) == "os.environ":
            if not isinstance(node.slice, ast.Constant) or node.slice.value not in PUBLIC_ENV:
                return "Direct inspection of non-public environment values is prohibited."
        if isinstance(node, ast.Attribute) and ast.unparse(node) == "os.environ":
            parent = parents.get(node)
            presence_check = isinstance(parent, ast.Compare) and all(isinstance(op, (ast.In, ast.NotIn)) for op in parent.ops)
            if not presence_check and not isinstance(parent, (ast.Subscript, ast.Attribute)):
                return "Process-environment dumps are prohibited."
    return None


def executable_code_reason(name, code, cwd, root, config, depth):
    if name in SHELLS:
        return check_shell(code, cwd, root, config, depth + 1)
    if name.startswith("python"):
        return python_reason(code, cwd, root, config, depth)
    # Restrict this scan to actual interpreter code, never patch bodies or reader patterns.
    if re.search(r"\b(?:ENV|process\.env|os\.environ)\b", code):
        keys = re.findall(r"(?:ENV(?:\.fetch\()?\[?|process\.env(?:\.|\[))\s*[\"']?([A-Z][A-Z_0-9]*)", code)
        if not keys or any(key not in PUBLIC_ENV for key in keys):
            return "Direct inspection of non-public environment values is prohibited."
    for value in re.findall(r"(?:system|exec)\s*\(?\s*['\"]([^'\"]+)['\"]", code):
        reason = check_shell(value, cwd, root, config, depth + 1)
        if reason:
            return reason
    return None


def invocation_reason(call, cwd, root, config, depth):
    argv = unwrap(call.argv)
    if not argv:
        return None
    name = Path(argv[0]).name
    if name == "eval":
        return check_shell(" ".join(argv[1:]), cwd, root, config, depth + 1)
    if name.startswith("python") and argv[1:3] == ["-m", "pip"]:
        from shell_input import Invocation
        return invocation_reason(Invocation(["pip", *argv[3:]]), cwd, root, config, depth + 1)
    if name in {"then", "do", "else", "if", "while", "until", "!"}:
        return check_shell(shlex.join(argv[1:]), cwd, root, config, depth + 1)
    if name == "git":
        reason = git_reason(argv)
        if reason:
            return reason
        refs = [x.split(":", 1)[-1] for x in argv[1:] if ":" in x and not x.startswith("--")]
        paths = argv[argv.index("--") + 1:] if "--" in argv else argv[2:] if argv[1:2] == ["diff"] else []
        if any(secret_path(x) for x in [*refs, *paths]):
            return "Direct secret-file inspection through Git is prohibited."
    if name in {"sudo", "doas"}:
        return "Privilege escalation is an operator action."
    if name in {"gh", "glab"} and len(argv) > 2 and argv[1] in {"pr", "mr", "release"} and argv[2] in {"create", "merge", "close", "delete", "edit"}:
        return "Publication and remote mutations are operator-only."
    if name in {"rm", "rmdir", "shred", "unlink", "truncate", "mv"}:
        for value in argv[1:]:
            if not value.startswith("-"):
                reason = mutation_reason(value, cwd, root, config)
                if reason:
                    return reason
    if name in {"chmod", "chown", "chgrp"}:
        for value in argv[2:]:
            if not value.startswith("-"):
                reason = mutation_reason(value, cwd, root, config)
                if reason:
                    return reason
    if name == "cp" and len(argv) > 2:
        target = argv[-1]
        for i, value in enumerate(argv[:-1]):
            if value in {"-t", "--target-directory"}:
                target = argv[i + 1]
            elif value.startswith("--target-directory="):
                target = value.split("=", 1)[1]
        reason = mutation_reason(target, cwd, root, config)
        if reason:
            return reason
    if name == "find" and any(x in {"-delete", "-exec", "-execdir", "-ok", "-okdir"} for x in argv):
        return "find execution/deletion is operator-only; list paths first."
    if name == "rsync" and any(x.startswith("--delete") for x in argv):
        reason = mutation_reason(argv[-1], cwd, root, config)
        if reason:
            return reason
    if name.startswith("mkfs") or name == "dd" and any(x.startswith("of=/dev/") for x in argv):
        return "Device mutation is prohibited."
    if name in READERS or name in {"source", "."}:
        paths = reader_paths(argv) if name in READERS else argv[1:]
        for value in paths:
            candidate = Path(value).expanduser()
            candidate = candidate if candidate.is_absolute() else cwd / candidate
            if secret_path(candidate) or secret_path(candidate.resolve()):
                return "Direct secret-file inspection is prohibited."
    if name == "printenv" or name == "env" or name == "set" and len(argv) == 1:
        return "Process-environment dumps are prohibited."
    if name in {"export", "declare", "typeset"} and any(x.startswith("-") and "p" in x for x in argv[1:]):
        return "Process-environment dumps are prohibited."
    if name == "apply_patch" and call.stdin:
        return patch_reason(call.stdin, cwd, root, config)
    if name in SHELLS or re.fullmatch(r"python[\d.]*|ruby|node|perl", name):
        if call.generated_input:
            return "Generated executable stdin requires operator review; use an explicit command or reviewed file."
        script = next((word for word in argv[1:] if not word.startswith("-")), "")
        if Path(script).name == "run-exclusive.py":
            offset = next((i + 1 for i, x in enumerate(argv) if x in {"check", "edit"}), len(argv))
            from shell_input import Invocation
            return invocation_reason(Invocation(argv[offset:], call.stdin), cwd, root, config, depth + 1)
        code = call.stdin
        for i, value in enumerate(argv[:-1]):
            if value in {"-c", "-lc", "-e", "--eval"}:
                code = argv[i + 1]
        if code:
            reason = executable_code_reason(name, code, cwd, root, config, depth)
            if reason:
                return reason
    if name in {"sqlite3", "psql", "mysql"} and any(re.search(r"\b(?:DROP\s+(?:TABLE|DATABASE)|TRUNCATE\s+TABLE)\b", x, re.I) for x in argv[1:]):
        return "Destructive SQL is operator-only."
    if name in {"make", "gmake"} and any(x in config.get("operator_make_targets", []) or x.startswith(("push-", "deploy-", "migrate-", "_sync-", "_remote-", "_setup-")) for x in argv[1:]):
        return "Deployment and live mutation targets are operator-only."
    for arm in config.get("command_denials", []):
        if re.match(arm["pattern"], shlex.join([name, *argv[1:]])):
            return arm["reason"]
    return None


def check_shell(text, cwd, root, config, depth=0):
    try:
        code, bodies = split_heredocs(text)
        expanded = list(expanded_variables(code))
        for body, quoted in bodies.values():
            if not quoted:
                expanded.extend(expanded_variables(body.replace("'", "").replace('"', "")))
        if any(re.search(r"SECRET|TOKEN|PASSWORD|API_KEY|PRIVATE_KEY", key, re.I) for key in expanded):
            return "Secret-value expansion is prohibited; pass configuration through normal application boot."
        for call in invocations(text, depth):
            for direction, target in call.redirects:
                if target in {"/dev/null", "&1", "&2"} or target.isdecimal():
                    continue
                if secret_path(target):
                    return "Secret-file redirection is prohibited."
                if direction != "<":
                    reason = mutation_reason(target, cwd, root, config)
                    if reason:
                        return reason
            argv = unwrap(call.argv)
            if argv and Path(argv[0]).name == "cd" and len(argv) == 2:
                _, cwd = resolve(argv[1], cwd)
            reason = invocation_reason(call, cwd, root, config, depth)
            if reason:
                return reason
    except (ValueError, KeyError, OSError, RuntimeError, RecursionError):
        return "Shell request could not be inspected; simplify the executable command."
    return None
