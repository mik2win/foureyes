#!/usr/bin/env python3
"""Dead-reference gate for project-owned Claude and Codex instructions.

  python3 tools/lint-refs.py --provider auto --project /absolute/project
  python3 .agents/tools/lint-refs.py --provider codex

Auto scans both installed providers. Manifest-owned kit examples are skipped; mixed files
retain checks for project content. Project profile supplies local-only artifact locations.
Existing deliberate-reference baselines remain supported with --baseline-mode.
Stdlib only. No secrets, symlink traversal, home configuration or Git mutations.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"[*{}<>$|\s]|\.\.\.|…|\bNN\b|YYYY|\bXXX\b")
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
SCHEME_RE = re.compile(r"^[a-z]+://")

CLAUDE_GLOBS = [
    "CLAUDE.md", ".claude/PROJECT.md", ".claude/GUIDE.md", ".claude/CONTEXT.md",
    ".claude/rules/**/*.md", ".claude/references/**/*.md", ".claude/agents/*.md",
    ".claude/skills/**/*.md", ".claude/commands/*.md", ".claude/output-styles/*.md",
]
CODEX_GLOBS = [
    "AGENTS.md", "AGENTS.override.md", ".agents/PROJECT.md", ".agents/CONTEXT.md",
    ".agents/rules/**/*.md", ".agents/references/**/*.md", ".agents/docs/**/*.md",
    ".agents/skills/**/*.md", ".codex/agents/*.toml",
]
PROVIDERS = ["claude", "codex"]
SCAN_GLOBS = CLAUDE_GLOBS + CODEX_GLOBS
# Trees that exist on a laptop and never on a fresh clone. The plans and backlog locations
# are read from PROJECT.md and added to these.
LOCAL_ONLY = [".claude/agent-memory/", ".claude/worktrees/", ".claude/plans/", ".agents/plans/", ".agents/.kit-base/", ".agents/.kit-backups/", ".agents/.kit-incoming/"]


def git_root() -> Path:
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=5)
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return Path.cwd()


ROOT = git_root()
BASELINE_FILE = ROOT / ".lint-refs-baseline"


def safe_path(path: Path) -> bool:
    try:
        parts = path.relative_to(ROOT).parts
        if ".." in parts or not path.resolve().is_relative_to(ROOT):
            return False
    except ValueError:
        return False
    if any(p.lower().startswith((".env", "secret", ".secret", "credential", "auth"))
           or p.lower() in {".ssh", ".aws", ".git", "sessions", "transcripts", "memory"}
           or p.lower().endswith((".pem", ".key", ".p12", ".pfx")) for p in parts):
        return False
    if path.is_file() and path.stat().st_nlink != 1:
        return False
    return not any(p.is_symlink() for p in (path, *path.parents) if p != ROOT)


def read_project() -> str:
    profiles = [ROOT / (".agents" if provider == "codex" else ".claude") / "PROJECT.md" for provider in PROVIDERS]
    profiles.append(ROOT / "PROJECT.md")
    return "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in profiles if safe_path(p) and p.is_file())


def path_roots() -> list[str]:
    """First path segments worth resolving: the repo's own top-level directories, plus `.claude`.

    Deliberately the tree and not a hardcoded stack list, so the tool needs no per-project
    configuration. The trade-off it buys: a citation whose entire top-level root was deleted is
    not checked, because nothing is left to anchor it. This tool is for the common rot — a file
    renamed or moved inside a tree that still exists. Bare fragments that merely look like paths
    ("put it in `hooks/`") are not roots, and that is why they are not flagged.
    """
    roots = {p.name for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")}
    roots.update({".claude", ".agents", ".codex"})
    return sorted(r for r in roots if r and r not in ("node_modules", "vendor"))


def local_only(project: str) -> list[str]:
    out = list(LOCAL_ONLY)
    for label in (r"Plans location", r"Backlog\s*/\s*decomposition location", r"Archive on done"):
        m = re.search(rf"(?i)\*\*{label}[^:]*:\*\*\s*(.+)", project)
        if not m:
            continue
        token = re.match(r"`([^`]+)`", m.group(1).strip())
        value = re.sub(r"<[^>]*>", "", token.group(1) if token else m.group(1).split()[0]).strip()
        if value and value not in ("n/a", "local"):
            out.append(value.rstrip("/") + "/")
    return out


def kit_owned() -> set[str]:
    owned = set()
    for provider in PROVIDERS:
        prefix = ".agents" if provider == "codex" else ".claude"
        manifest = ROOT / prefix / ".kit-manifest.json"
        if not safe_path(manifest) or not manifest.exists():
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        if data.get("schema_version", 1) == 2:
            if data.get("provider") != provider:
                raise ValueError("manifest provider mismatch")
            for key, entry in data.get("files", {}).items():
                if not isinstance(entry, dict):
                    raise ValueError("invalid manifest entry")
                if entry.get("ownership") == "kit-owned":
                    owned.add(key)
        else:
            owned.update(f"{prefix}/{key}" for key in data.get("files", {}))
    return owned


def scanned_files() -> list[str]:
    kit, seen = kit_owned(), set()
    for pattern in SCAN_GLOBS:
        for path in sorted(ROOT.glob(pattern)):
            rel = str(path.relative_to(ROOT))
            if rel not in kit and safe_path(path) and path.is_file() and path.stat().st_nlink == 1:
                seen.add(rel)
    return sorted(seen)


def scanned_text(source: str) -> str:
    text = (ROOT / source).read_text(encoding="utf-8", errors="ignore")
    # Shipped managed instructions cite stack-neutral examples; project prose around them
    # stays checked, and an adapted block stays visible to the gate.
    manifest = ROOT / ".agents/.kit-manifest.json"
    if "codex" in PROVIDERS and safe_path(manifest) and manifest.is_file():
        entry = json.loads(manifest.read_text()).get("files", {}).get(source, {})
        if isinstance(entry, dict) and entry.get("ownership") == "mixed":
            rel = entry.get("base_blob", "")
            if re.fullmatch(r"\.agents/\.kit-base/[a-f0-9]{64}", rel):
                base = ROOT / rel
                if safe_path(base) and base.is_file():
                    import hashlib
                    data = base.read_bytes()
                    if hashlib.sha256(data).hexdigest() == entry.get("base_hash"):
                        block = data.decode("utf-8")
                        text = text.replace(block, "\n" * block.count("\n"), 1)
    return text


def normalize(token: str) -> str:
    token = token.strip()
    token = re.sub(r"^\./", "", token)
    token = re.sub(r"#L?\d.*$", "", token)      # a line anchor in a link
    token = re.sub(r"::[\w:.#?!]+$", "", token)  # path.py::symbol
    token = re.sub(r":\d+(?:-\d+)?$", "", token)  # path.py:214, path.py:10-20
    return re.sub(r"[.,;:)]+$", "", token)


def is_candidate(path: str, roots: list[str], skip: list[str]) -> bool:
    if not path or PLACEHOLDER_RE.search(path) or SCHEME_RE.match(path):
        return False
    if any(path.startswith(prefix) for prefix in skip):
        return False
    return any(path.startswith(root + "/") for root in roots)


def exists(path: str, source: str) -> bool:
    return any(safe_path(p) and p.exists() for p in (ROOT / path, (ROOT / source).parent / path))


def main(argv: list[str]) -> int:
    global ROOT, BASELINE_FILE, PROVIDERS, SCAN_GLOBS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=["auto", "claude", "codex"], default="auto")
    parser.add_argument("--project", type=Path)
    parser.add_argument("--baseline-mode", action="store_true")
    args = parser.parse_args(argv)
    if args.project:
        if not args.project.is_absolute() or not args.project.is_dir() or any(p.is_symlink() for p in (args.project, *args.project.parents)):
            print("lint-refs: --project must be an existing absolute non-symlink root")
            return 2
        ROOT = args.project.resolve()
        BASELINE_FILE = ROOT / ".lint-refs-baseline"
    PROVIDERS = [p for p in ("claude", "codex") if (args.provider == "auto" or p == args.provider)
                 and ((ROOT / ".claude").is_dir() if p == "claude" else any((ROOT / d).is_dir() for d in (".agents", ".codex")) or (ROOT / "AGENTS.md").is_file())]
    if any(not safe_path(ROOT / prefix) for prefix in (".agents", ".codex", ".claude") if (ROOT / prefix).is_symlink()):
        print("lint-refs: symlinked provider directory is outside the scan boundary", file=sys.stderr)
        return 2
    SCAN_GLOBS = (CLAUDE_GLOBS if "claude" in PROVIDERS else []) + (CODEX_GLOBS if "codex" in PROVIDERS else [])
    if not PROVIDERS:
        print("lint-refs: no selected provider installation — nothing to check")
        return 0

    project = read_project()
    roots, skip = path_roots(), local_only(project)
    files = scanned_files()

    dead: list[tuple[str, str]] = []   # (key, message)
    checked = 0
    for source in files:
        in_fence = False
        for number, line in enumerate(scanned_text(source).splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            tokens = BACKTICK_RE.findall(line) + LINK_RE.findall(line)
            seen_here: list[str] = []
            for token in tokens:
                path = normalize(token)
                if path in seen_here or not is_candidate(path, roots, skip):
                    continue
                seen_here.append(path)
                checked += 1
                if not exists(path, source):
                    dead.append((f"{source}|{path}", f"{source}:{number}: `{path}` does not exist"))

    keys = sorted({key for key, _ in dead})
    if "--baseline-mode" in argv:
        if not safe_path(BASELINE_FILE):
            print("lint-refs: unsafe baseline path")
            return 2
        BASELINE_FILE.write_text("\n".join(keys) + ("\n" if keys else ""), encoding="utf-8")
        print(f"lint-refs: baseline written to {BASELINE_FILE.name} ({len(keys)} entries)")
        return 0

    baseline: set[str] = set()
    if safe_path(BASELINE_FILE) and BASELINE_FILE.exists():
        baseline = {l.strip() for l in BASELINE_FILE.read_text(encoding="utf-8").splitlines() if l.strip()}

    for key in sorted(baseline - set(keys)):
        print(f"lint-refs: stale baseline entry `{key}` — the reference is gone or now resolves; delete the line")

    new_dead = [msg for key, msg in dead if key not in baseline]
    if not new_dead:
        suppressed = len([k for k in keys if k in baseline])
        extra = f", {suppressed} baselined" if suppressed else ""
        print(f"lint-refs: OK ({checked} path references in {len(files)} files{extra})")
        return 0

    print(f"lint-refs: {len(new_dead)} dead reference(s) of {checked} checked in {len(files)} files")
    for msg in new_dead:
        print(msg)
    print()
    print("Point each reference at the file that now holds the code, or drop it if nothing does.")
    print(f"A path cited on purpose (a rule naming a layer that must not exist) goes into {BASELINE_FILE.name}.")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError) as exc:
        print(f"lint-refs: {exc}", file=sys.stderr)
        sys.exit(2)
