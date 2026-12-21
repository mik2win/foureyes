#!/usr/bin/env python3
"""Structural validation for the FourEyes kit.

Everything here is a property the kit already relies on being true. Nothing is style.
Stdlib only — no pip install on the runner, and it runs identically on a laptop.

  python3 tools/validate-kit.py --provider claude --stats
  python3 tools/validate-kit.py --provider codex  # observed capabilities only
  python3 tools/validate-kit.py --provider-root /tmp/project/.claude
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ROOT = REPO_ROOT / "claude"
PROVIDER = "claude"
OBSERVED: list[Path] = []
REPO_DOCS: list[Path] = []
SKILL_FILES: list[Path] = []
AGENT_FILES: list[Path] = []
HOOK_FILES: list[Path] = []

# The harness truncates `description` + `when_to_use` at this many characters in the
# skill listing. A skill that overruns it silently loses its trailing keywords — the
# very ones Claude matches a prompt against. Source: code.claude.com/docs/en/skills.
LISTING_CAP = 1536

errors: list[str] = []
warnings: list[str] = []

def err(path: Path, msg: str) -> None:
    errors.append(f"{display(path)}: {msg}")


def warn(path: Path, msg: str) -> None:
    warnings.append(f"{display(path)}: {msg}")


def display(path: Path) -> str:
    for base in (REPO_ROOT, ROOT):
        if path.is_relative_to(base):
            return str(path.relative_to(base))
    return str(path)


def safe_name(name: str) -> bool:
    lower = name.lower()
    return not (lower.startswith((".env", "secret", "credentials", "auth"))
                or lower in {".git", "_backlog", ".ssh", ".aws", "sessions", "transcripts", "memory"}
                or lower.endswith((".pem", ".key", ".p12", ".pfx", ".keystore"))
                or lower in {"id_rsa", "id_ed25519"})


def safe_files(root: Path) -> list[Path]:
    """Never traverse development config, private stores or symlinks."""
    found = []
    for directory, dirs, names in os.walk(root, followlinks=False):
        base = Path(directory)
        dirs[:] = sorted(d for d in dirs if safe_name(d)
                         and d not in {".claude", ".kit-incoming", ".kit-backups", ".bootstrap-backup", ".kit-base"}
                         and not (base / d).is_symlink())
        for name in sorted(names):
            path = base / name
            if safe_name(name) and not path.is_symlink() and path.is_file():
                found.append(path)
    return sorted(found)


def configure(args: argparse.Namespace) -> bool:
    global REPO_ROOT, ROOT, PROVIDER, OBSERVED, REPO_DOCS, SKILL_FILES, AGENT_FILES, HOOK_FILES
    REPO_ROOT = args.repo_root.resolve()
    PROVIDER = args.provider
    ROOT = args.provider_root.resolve() if args.provider_root else REPO_ROOT / PROVIDER
    legacy = all((REPO_ROOT / p).exists() for p in
                 ("_kit/KIT.md", "skills", "PROJECT.template.md", "settings.template.json", "CLAUDE.snippet.md"))
    if not args.provider_root and PROVIDER == "claude" and legacy:
        if ROOT.exists():
            err(REPO_ROOT, "ambiguous Claude source: select --provider-root <checkout>/claude or the legacy root")
            return False
        ROOT = REPO_ROOT
    if not ROOT.is_dir():
        err(ROOT, f"missing {PROVIDER} provider root")
        return False
    OBSERVED = safe_files(ROOT)
    if ROOT == REPO_ROOT:  # Legacy source: keep repository infrastructure out of payload scope.
        OBSERVED = [p for p in OBSERVED if p.relative_to(ROOT).parts[0] in
                    {"skills", "agents", "hooks", "rules", "docs", "schemas", "output-styles", "_kit"}
                    or p.name in {"PROJECT.template.md", "CLAUDE.snippet.md", "settings.template.json",
                                  "settings.stop-gate.example.json", "settings.skill-hint.example.json",
                                  "settings.notifications.example.json"}]
    if not OBSERVED:
        err(ROOT, "empty provider file set; no capabilities checked")
        return False
    if PROVIDER == "claude":
        for name in ("skills", "agents", "hooks", "rules", "docs", "schemas", "output-styles", "_kit"):
            if not any(p.is_relative_to(ROOT / name) for p in OBSERVED):
                err(ROOT / name, "missing or empty expected Claude directory")
        for name in ("PROJECT.template.md", "CLAUDE.snippet.md", "settings.template.json",
                     "settings.stop-gate.example.json", "settings.skill-hint.example.json",
                     "settings.notifications.example.json", "_kit/KIT.md"):
            if ROOT / name not in OBSERVED:
                err(ROOT / name, "missing expected Claude release file")
        SKILL_FILES = sorted(ROOT.glob("skills/*/SKILL.md"))
        AGENT_FILES = sorted(ROOT.glob("agents/*.md"))
        HOOK_FILES = sorted(ROOT.glob("hooks/*.sh"))
        for name, files in (("skills/*/SKILL.md", SKILL_FILES), ("agents/*.md", AGENT_FILES), ("hooks/*.sh", HOOK_FILES)):
            if not files:
                err(ROOT, f"empty expected glob: {name}")
    else:
        SKILL_FILES = sorted(ROOT.glob(".agents/skills/*/SKILL.md"))
        AGENT_FILES = sorted(ROOT.glob(".codex/agents/*.toml"))
        HOOK_FILES = sorted(ROOT.glob(".codex/hooks/*.sh"))
    SKILL_FILES = [p for p in SKILL_FILES if p in OBSERVED]
    AGENT_FILES = [p for p in AGENT_FILES if p in OBSERVED]
    HOOK_FILES = [p for p in HOOK_FILES if p in OBSERVED]
    capability_globs = (("skills", SKILL_FILES), ("agents", AGENT_FILES), ("hooks", HOOK_FILES)) if PROVIDER == "claude" else (
        (".agents/skills", SKILL_FILES), (".codex/agents", AGENT_FILES), (".codex/hooks", HOOK_FILES))
    for directory, files in capability_globs:
        if (ROOT / directory).exists() and not files:
            err(ROOT / directory, "capability directory present but expected file glob is empty")
    REPO_DOCS = [REPO_ROOT / name for name in
                 ("README.md", "README.ru.md", "CONTRIBUTING.md", "CHANGELOG.md", "CODE_OF_CONDUCT.md", "SECURITY.md")
                 if (REPO_ROOT / name).is_file() and not (REPO_ROOT / name).is_symlink()]
    for directory in ("guide", ".github"):
        if not (REPO_ROOT / directory).is_symlink():
            REPO_DOCS.extend(p for p in safe_files(REPO_ROOT / directory) if p.suffix == ".md")
    return True


def parse_frontmatter(text: str) -> dict | None:
    """Minimal YAML-frontmatter reader for the flat `key: value` shape the kit uses.

    Handles folded/literal block scalars (`>`, `>-`, `|`) because every skill
    description is written as one. Returns None when there is no frontmatter at all.
    """
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    body = text[4:end].split("\n")

    data: dict[str, str] = {}
    key = None
    block: list[str] = []
    for line in body:
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", line)
        if m and not line.startswith((" ", "\t")):
            if key is not None:
                data[key] = " ".join(s.strip() for s in block).strip()
            key, first = m.group(1), m.group(2).strip()
            block = [] if first in (">", ">-", "|", "|-", "") else [first]
        elif key is not None:
            block.append(line)
    if key is not None:
        data[key] = " ".join(s.strip() for s in block).strip()
    return data


def check_frontmatter_syntax() -> None:
    """Every frontmatter block must survive a real YAML parser.

    The reader above is deliberately forgiving; the harness's is not. The failure that
    actually happens: a plain (unquoted) scalar containing `": "` — `memory: project`,
    `concurrently: disjoint` — which YAML reads as a nested mapping key and rejects. The
    file then loads with no `paths:`, silently. Backticks mean nothing to a parser.

    PyYAML is used when importable; the hazard lint below is stdlib and always runs, so
    a laptop without PyYAML still catches the class.
    """
    try:
        import yaml  # noqa: PLC0415 — optional; the lint below is the stdlib fallback
    except ImportError:
        yaml = None

    targets = [p for p in OBSERVED if p.name == "SKILL.md" or
               (p.suffix == ".md" and any(part in {"agents", "rules"} for part in p.relative_to(ROOT).parts))]
    for path in targets:
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            continue
        end = text.find("\n---", 3)
        if end == -1:
            err(path, "frontmatter opened but never closed")
            continue
        block = text[4:end]

        if yaml is not None:
            try:
                yaml.safe_load(block)
            except Exception as exc:  # noqa: BLE001 — any parser complaint is fatal
                err(path, f"frontmatter is not valid YAML: {str(exc).splitlines()[0]}")
                continue

        for i, line in enumerate(block.splitlines(), 2):
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):[ \t]+(\S.*)$", line)
            if not m:
                continue
            value = m.group(2).rstrip()
            if value[0] in "\"'>|[{#&*!%@`":  # quoted, block, flow, or already-indicated
                continue
            if ": " in value or value.endswith(":") or " #" in value:
                err(path, f"line {i}: plain scalar for `{m.group(1)}` carries a YAML "
                          f"indicator — fold it into a `>-` block")


def check_frontmatter_files() -> list[tuple[Path, dict]]:
    """skills/*/SKILL.md and agents/*.md must carry a name + description."""
    found = []
    for path in SKILL_FILES:
        fm = parse_frontmatter(path.read_text(encoding="utf-8"))
        if fm is None:
            err(path, "no YAML frontmatter")
            continue
        expected = path.parent.name
        if fm.get("name") != expected:
            err(path, f"frontmatter name {fm.get('name')!r} != directory {expected!r}")
        if not fm.get("description"):
            err(path, "empty or missing description")
        found.append((path, fm))

    for path in AGENT_FILES if PROVIDER == "claude" else []:
        fm = parse_frontmatter(path.read_text(encoding="utf-8"))
        if fm is None:
            err(path, "no YAML frontmatter")
            continue
        if fm.get("name") != path.stem:
            err(path, f"frontmatter name {fm.get('name')!r} != filename {path.stem!r}")
        if not fm.get("description"):
            err(path, "empty or missing description")
        if not fm.get("tools"):
            warn(path, "no explicit `tools:` — the agent inherits everything")
    return found


def check_listing_budget(skills: list[tuple[Path, dict]], stats: bool) -> None:
    """Only model-invocable skills claim listing budget; each is capped per-skill."""
    invocable = [
        (p, fm) for p, fm in skills
        if str(fm.get("disable-model-invocation", "")).lower() != "true"
    ]
    rows = []
    for path, fm in invocable:
        size = len(fm.get("description", "")) + len(fm.get("when_to_use", ""))
        rows.append((size, path.parent.name))
        if size > LISTING_CAP:
            err(path, f"description is {size} chars, over the {LISTING_CAP} listing cap "
                      f"— the harness will truncate it and strip its trailing keywords")
        elif size > LISTING_CAP * 0.9:
            warn(path, f"description is {size} chars, within 10% of the {LISTING_CAP} cap")

    if stats:
        total = sum(s for s, _ in rows)
        print(f"\nListing budget — {len(invocable)} model-invocable of {len(skills)} skills, "
              f"{total} chars total")
        for size, name in sorted(rows, reverse=True):
            bar = "#" * max(1, round(size / LISTING_CAP * 40))
            print(f"  {size:5d}/{LISTING_CAP}  {bar:<40}  {name}")


FENCE = re.compile(r"^```.*?^```", re.S | re.M)
INLINE_CODE = re.compile(r"`([^`\n]+)`")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+\.md)(?:#[^)]*)?\)")

# Unprefixed paths in payload refer to the provider, while repository docs can name
# claude/ or codex/ explicitly. Installed kit paths map back to the selected release;
# project-owned docs/adr and generated PROJECT.md/settings.json remain outside scope.
KIT_DIRS = ("rules/", "skills/", "agents/", "hooks/", "_kit/", "schemas/")

KIT_PATH = re.compile(
    r"^((?:" + "|".join(map(re.escape, KIT_DIRS)) + r")\S*\.md|docs/[^/`]+\.md)$"
)


def _placeholder(target: str) -> bool:
    return any(c in target for c in "<>$*")


def check_links() -> None:
    """Two classes of reference, both of which have gone stale in this kit before.

    1. Markdown links — resolved from the linking file's own directory.
    2. Backticked kit paths — resolved from the kit root. This is the class that bites:
       a skill telling a session to `Read` a path is a link the reader follows, but no
       markdown tooling has ever checked it.
    """
    for path in sorted(set(REPO_DOCS + [p for p in OBSERVED if p.suffix == ".md"])):
        raw = path.read_text(encoding="utf-8")
        prose = INLINE_CODE.sub(" ", FENCE.sub("", raw))

        for target in MD_LINK.findall(prose):
            if target.startswith(("http://", "https://")) or _placeholder(target):
                continue
            if target in {".claude/PROJECT.md", ".agents/PROJECT.md"}:
                continue  # Generated project facts, never a shipped file.
            resolved = installed_path(target, path) or (path.parent / target)
            if not resolved.exists():
                err(path, f"dead link -> {target}")

        for span in INLINE_CODE.findall(FENCE.sub("", raw)):
            span = span.strip()
            if _placeholder(span):
                continue
            if span == ".claude/rules/project-overview.md" and any(
                f"`{span}`" in line and "(if present)" in line for line in raw.splitlines()
            ):
                continue  # Optional project context, not required by these packs.
            resolved = installed_path(span, path)
            if resolved is None and span.startswith(("claude/", "codex/")):
                relative = span.split("/", 1)[1]
                if KIT_PATH.match(relative):
                    resolved = REPO_ROOT / span
            if resolved is None and KIT_PATH.match(span):
                if path in REPO_DOCS:
                    # Historical root docs (including CHANGELOG) describe Claude.
                    # Their old paths must not be reinterpreted as partial Codex files.
                    base = REPO_ROOT / "claude" if (REPO_ROOT / "claude").is_dir() else REPO_ROOT
                else:
                    base = ROOT if PROVIDER == "claude" else ROOT / ".agents"
                resolved = base / span
            if resolved is not None and not resolved.exists():
                err(path, f"dead kit path in backticks -> {span}")


def installed_path(target: str, referring: Path) -> Path | None:
    prefixes = {".claude/": ROOT} if PROVIDER == "claude" else {
        ".agents/": ROOT / ".agents", ".codex/": ROOT / ".codex"}
    for prefix, base in prefixes.items():
        if target.startswith(prefix) and (KIT_PATH.match(target[len(prefix):]) or
                (PROVIDER == "codex" and prefix == ".codex/" and
                 re.fullmatch(r"agents/[a-z0-9-]+\.toml", target[len(prefix):]))):
            relative = target[len(prefix):]
            # Pack CLAUDE.md describes that pack's conditional installed rules.
            if PROVIDER == "claude" and referring.is_relative_to(ROOT / "_kit/rules-library"):
                pack = referring.relative_to(ROOT / "_kit/rules-library").parts[0]
                pack_target = ROOT / "_kit/rules-library" / pack / "claude" / relative
                if pack_target.exists():
                    return pack_target
            return base / relative
    return None


def check_hooks() -> None:
    """Hooks must parse and be executable — a non-executable hook fails silently."""
    for path in HOOK_FILES:
        if subprocess.run(["bash", "-n", str(path)], capture_output=True).returncode != 0:
            err(path, "bash syntax error")
        if not path.stat().st_mode & 0o111:
            err(path, "not executable — the harness will not run it")


def check_json() -> None:
    for path in (p for p in OBSERVED if p.suffix == ".json"):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            err(path, f"invalid JSON: {e}")


def check_toml() -> None:
    files = [p for p in OBSERVED if p.suffix == ".toml"]
    if PROVIDER != "codex" or not files:
        return
    try:
        import tomllib
    except ImportError:
        err(ROOT, "observed TOML requires Python 3.11+ (stdlib tomllib); TOML was NOT checked")
        return
    for path in files:
        try:
            tomllib.loads(path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            err(path, f"invalid TOML: {exc}")


def check_codex_context() -> None:
    if PROVIDER != "codex" or not any(p.name in {"AGENTS.snippet.md", "PROJECT.template.md"} for p in OBSERVED):
        return  # Validate context only when its entrypoint is present.
    required = ("AGENTS.snippet.md", ".agents/PROJECT.template.md", ".agents/rules/INDEX.md",
                ".agents/docs/codex-runtime.md", ".agents/docs/review-output.md",
                ".agents/schemas/finding.schema.json", ".codex/config.template.toml", ".codex/gitconfig",
                ".codex/rules/foureyes.rules")
    for name in required:
        if ROOT / name not in OBSERVED:
            err(ROOT / name, "missing expected Codex context release file")
    index = ROOT / ".agents/rules/INDEX.md"
    if index not in OBSERVED:
        return
    raw = index.read_text(encoding="utf-8")
    routed = set(MD_LINK.findall(raw))
    generic = [p for p in OBSERVED if p.is_relative_to(ROOT / ".agents/rules/_generic") and p.suffix == ".md"]
    if not generic:
        err(index, "no generic rules; routing set must be nonempty")
    for path in generic:
        if path.relative_to(index.parent).as_posix() not in routed:
            err(index, f"unrouted generic rule -> {path.name}")
    for target in routed:
        if target.startswith(("http:", "https:")):
            continue
        candidate = index.parent / target
        if candidate.is_symlink() or not candidate.resolve().is_relative_to(ROOT / ".agents"):
            err(index, f"rule route escapes safe instruction tree -> {target}")
    snippet = ROOT / "AGENTS.snippet.md"
    if snippet in OBSERVED:
        content = snippet.read_text(encoding="utf-8")
        for target in (".agents/PROJECT.md", ".agents/rules/INDEX.md", ".agents/docs/codex-runtime.md"):
            if target not in content:
                err(snippet, f"missing context entrypoint -> {target}")


def check_codex_permissions(native: bool) -> None:
    if PROVIDER != "codex":
        return
    config = ROOT / ".codex/config.template.toml"
    if config in OBSERVED and ROOT / "AGENTS.snippet.md" in OBSERVED:
        try:
            import tomllib
            data = tomllib.loads(config.read_text(encoding="utf-8"))
        except (ImportError, ValueError):
            return  # check_toml already reports the parser failure.
        if any(key in data for key in ("sandbox_mode", "sandbox_workspace_write", "profiles")):
            err(config, "permission profiles must not mix with legacy sandbox/config-profile settings")
        if data.get("approval_policy") != "on-request":
            err(config, "conservative template requires on-request escalation")
        if data.get("default_permissions") != "foureyes-workspace":
            err(config, "default must select foureyes-workspace")
        profiles = data.get("permissions", {})
        if not isinstance(profiles, dict) or any(not isinstance(p, dict) for p in profiles.values()):
            err(config, "permissions must contain profile tables")
            return
        workspace = profiles.get("foureyes-workspace", {})
        fs = workspace.get("filesystem", {})
        if not isinstance(fs, dict) or not isinstance(fs.get(":workspace_roots", {}), dict):
            err(config, "filesystem/workspace scopes must be tables")
            return
        scopes = fs.get(":workspace_roots", {})
        if workspace.get("workspace_roots") or ":root" in fs:
            err(config, "template must not add machine/global roots")
        if fs.get(":minimal") != "read" or scopes.get(".") != "write":
            err(config, "expected minimal reads and workspace writes")
        if fs.get(":tmpdir") != "read" or fs.get(":slash_tmp") != "read":
            err(config, "external temporary directories must remain read-only")
        if any(key not in {":minimal", ":tmpdir", ":slash_tmp", ":workspace_roots", "glob_scan_max_depth"} and access != "deny" for key, access in fs.items()):
            err(config, "unexpected filesystem grant; extra runtime paths require explicit reconciliation")
        for target in (".git", ".codex", "AGENTS.md", "AGENTS.override.md"):
            if scopes.get(target) != "read":
                err(config, f"policy path must stay read-only -> {target}")
        for target in ("**/.env", "**/.env.*", "**/secrets", "**/credentials", "**/*.pem", "**/*.key"):
            if scopes.get(target) != "deny":
                err(config, f"missing secret-path denial -> {target}")
        for name, profile in profiles.items():
            network = profile.get("network", {})
            if not isinstance(network, dict):
                err(config, f"network must be a table -> {name}")
            elif network.get("enabled") is True:
                err(config, f"template must not enable command networking -> {name}")
        readonly = profiles.get("foureyes-readonly", {})
        readonly_fs = readonly.get("filesystem", {})
        readonly_scopes = readonly_fs.get(":workspace_roots", {}) if isinstance(readonly_fs, dict) else {}
        if readonly.get("extends") != "foureyes-workspace" or not isinstance(readonly_scopes, dict) or readonly_scopes.get(".") != "read":
            err(config, "readonly profile must inherit restrictions and narrow workspace access")
    files = [p for p in OBSERVED if p.suffix == ".rules" and p.is_relative_to(ROOT / ".codex/rules")]
    for path in files:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            if not tree.body:
                raise ValueError("empty command-rule set")
            for statement in tree.body:
                if not isinstance(statement, ast.Expr) or not isinstance(statement.value, ast.Call):
                    raise ValueError("only literal prefix_rule calls supported by this static check")
                call = statement.value
                if not isinstance(call.func, ast.Name) or call.func.id != "prefix_rule" or call.args:
                    raise ValueError("expected keyword-only prefix_rule")
                kwargs = {kw.arg: ast.literal_eval(kw.value) for kw in call.keywords}
                pattern = kwargs.get("pattern")
                if not isinstance(pattern, list) or not pattern or any(
                    not (isinstance(item, str) and item or isinstance(item, list) and item and
                         all(isinstance(part, str) and part for part in item)) for item in pattern):
                    raise ValueError("invalid prefix pattern")
                if kwargs.get("decision") not in {"forbidden", "prompt"}:
                    raise ValueError("template must not grant outside-sandbox allow (including implicit allow)")
        except (SyntaxError, ValueError, TypeError) as exc:
            err(path, f"invalid/rejected static command rules: {exc}")
            continue
        if native:
            executable = shutil.which("codex")
            if not executable:
                err(path, "native command-rule parser requested but codex is unavailable")
                continue
            try:
                result = subprocess.run([executable, "execpolicy", "check", "--rules", str(path),
                                         "--", "git", "add", "harmless-fixture.txt"],
                                        capture_output=True, text=True, timeout=20)
                verdict = json.loads(result.stdout) if result.returncode == 0 else {}
                if result.returncode or (path.name == "foureyes.rules" and verdict.get("decision") != "forbidden"):
                    err(path, "native parser failed or forbidden VCS prefix did not match")
            except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
                err(path, f"native command-rule check unavailable: {type(exc).__name__}")
    if files:
        print(f"Codex command rules: {len(files)} literal files checked; native parser {'requested' if native else 'NOT run'}; OS enforcement NOT established.")


def installed_binding_lines(path: Path) -> set[int]:
    """Allow generated bindings only when they name this installed project."""
    if PROVIDER != "codex" or path != ROOT / ".codex/config.toml" or ROOT / "AGENTS.snippet.md" in OBSERVED:
        return set()
    try:
        import tomllib
        text = path.read_text(encoding="utf-8")
        data = tomllib.loads(text)
    except (ImportError, ValueError):
        return set()
    profiles = data.get("permissions", {})
    workspace = profiles.get("foureyes-workspace") if isinstance(profiles, dict) else None
    if not isinstance(workspace, dict):
        return set()  # An adopted project may retain a different permission policy.
    expected_root = {str(ROOT): True}
    expected_git = str(ROOT / ".codex/gitconfig")
    environment_policy = data.get("shell_environment_policy", {})
    env = environment_policy.get("set", {}) if isinstance(environment_policy, dict) else {}
    env = env if isinstance(env, dict) else {}
    if workspace.get("workspace_roots") != expected_root:
        err(path, "workspace binding must name exactly the installed project root; run lifecycle update after moving it")
    if env.get("GIT_CONFIG_GLOBAL") != expected_git or env.get("GIT_CONFIG_NOSYSTEM") != "1":
        err(path, "Git environment must use the installed project configuration and disable system settings")
    allowed = set()
    section = ""
    root_line = f"{json.dumps(str(ROOT), ensure_ascii=False)} = true"
    git_line = f"GIT_CONFIG_GLOBAL = {json.dumps(expected_git, ensure_ascii=False)}"
    for i, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("["):
            section = stripped
        if section == "[permissions.foureyes-workspace.workspace_roots]" and stripped == root_line and workspace.get("workspace_roots") == expected_root:
            allowed.add(i)
        if section == "[shell_environment_policy.set]" and stripped == git_line and env.get("GIT_CONFIG_GLOBAL") == expected_git:
            allowed.add(i)
    return allowed


def check_no_local_paths() -> None:
    """A machine-local absolute path in a shipped file is a leak and breaks on clone."""
    pattern = re.compile(r"/Users/[a-z0-9_-]+/", re.I)
    for path in sorted(set(OBSERVED + REPO_DOCS)):
        if path.suffix not in (".md", ".json", ".sh", ".yaml", ".yml", ".toml", ".rules"):
            continue
        bindings = installed_binding_lines(path)
        for i, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if pattern.search(line) and i not in bindings:
                err(path, f"line {i}: machine-local absolute path")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("claude", "codex"), default="claude")
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--provider-root", type=Path, help="Explicit release or installed Claude root")
    parser.add_argument("--stats", action="store_true")
    parser.add_argument("--native-policy", action="store_true", help="Parse observed Codex rules with local execpolicy; executes no requested command")
    args = parser.parse_args()
    if not configure(args):
        for message in errors:
            print(f"ERROR {message}")
        return 1
    scope_root = display(ROOT) if ROOT.is_relative_to(REPO_ROOT) else str(ROOT)
    print(f"Scope: provider={PROVIDER}, root={scope_root}, observed={len(OBSERVED)} files; "
          f"repository docs={len(REPO_DOCS)}")
    if PROVIDER == "codex":
        print("Codex scope: observed files only; absent capabilities are NOT checked; "
              "no complete-release or operational claim; no Claude listing cap.")
    check_frontmatter_syntax()
    skills = check_frontmatter_files()
    if PROVIDER == "claude":
        check_listing_budget(skills, args.stats)
    check_links()
    check_hooks()
    check_json()
    check_toml()
    check_codex_context()
    check_codex_permissions(args.native_policy)
    check_no_local_paths()

    for w in warnings:
        print(f"warn  {w}")
    for e in errors:
        print(f"ERROR {e}")

    print(f"\n{len(skills)} skills · {len(AGENT_FILES)} agents · "
          f"{len(HOOK_FILES)} shell hooks observed — "
          f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
