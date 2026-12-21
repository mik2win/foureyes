"""Content-based ownership, planning, transactional apply and guarded recovery."""
from __future__ import annotations

import difflib
import json
import re
import sys
import tomllib
import uuid
from pathlib import Path
from . import permission_choices

from .packs import paths_block, select
from .safety import (LifecycleError, InterruptedTransaction, blob, canonical, checked, decode, digest, encode, files,
                     installed_path, load_blob, mode, read, relative, root_path, snapshot, write)

MANIFEST = ".agents/.kit-manifest.json"
TRANSFORM = "codex-install-v1"
MARKERS = {
    "markdown": ("<!-- feature-flow-kit:begin -->", "<!-- feature-flow-kit:end -->"),
    "toml": ("# feature-flow-kit:begin", "# feature-flow-kit:end"),
}


def payload(path: Path) -> Path:
    path = root_path(path)
    def signature(root):
        return all(checked(root, name).is_file() for name in (
            "_kit/KIT.md", "AGENTS.snippet.md", ".agents/PROJECT.template.md", ".codex/config.template.toml"))
    child = checked(path, "codex")
    if signature(path) and child.is_dir() and signature(child):
        raise LifecycleError("ambiguous release: pass explicit Codex payload")
    if signature(path):
        return path
    if child.is_dir() and signature(child):
        return child
    raise LifecycleError("missing Codex release signature; never select development configuration")


def source_files(source: Path) -> list[str]:
    out = ["AGENTS.snippet.md"]
    for start in (".agents", ".codex", "_kit"):
        candidates = files(source, start)
        if start == ".agents":
            candidates = [x for x in candidates if x.startswith((".agents/skills/", ".agents/rules/", ".agents/docs/", ".agents/schemas/", ".agents/tools/")) or x == ".agents/PROJECT.template.md"]
        elif start == ".codex":
            candidates = [x for x in candidates if x.startswith((".codex/agents/", ".codex/hooks/", ".codex/rules/")) or x in {".codex/config.template.toml", ".codex/gitconfig", ".codex/hooks.json"}]
        out.extend(candidates)
    return sorted(out)


def load_manifest(root: Path) -> dict:
    data = read(root, MANIFEST)
    if data is None:
        return {"schema_version": 2, "provider": "codex", "files": {}, "excluded": [], "packs": {}}
    result = json.loads(data)
    if result.get("provider", "codex") != "codex" or result.get("schema_version", 1) not in {1, 2}:
        raise LifecycleError("unsupported manifest provider/version")
    normalized = {}
    for target, entry in result.get("files", {}).items():
        if not target.startswith((".agents/", ".codex/")) and target not in {"AGENTS.md", ".gitignore"}:
            target = ".agents/" + target
        installed_path(target)
        normalized[target] = entry if isinstance(entry, dict) else {"ownership": "kit-owned", "base_hash": entry}
    result["files"] = normalized
    for target in result.get("excluded", []):
        installed_path(target)
    return result


def managed(data: bytes | None, kind: str) -> bytes | None:
    if data is None:
        return None
    begin, end = (x.encode() for x in MARKERS[kind])
    if data.count(begin) != data.count(end) or data.count(begin) > 1:
        raise LifecycleError("duplicate/unbalanced managed block")
    if begin not in data:
        return None
    first, last = data.index(begin), data.index(end) + len(end)
    if data[last:last + 1] == b"\n":
        last += 1
    return data[first:last]


def splice(current: bytes | None, new: bytes | None, kind: str) -> bytes:
    current = current or b""
    old = managed(current, kind)
    if old:
        return current.replace(old, new or b"", 1)
    if new is None:
        return current
    if kind == "toml" and b"[permissions." in new:
        # TOML has no root-table reset: put owned root keys before any existing table.
        table = re.search(rb"(?m)^\s*\[", current)
        if table:
            before, after = current[:table.start()], current[table.start():]
            return before + (b"\n" if before and not before.endswith(b"\n") else b"") + new + b"\n" + after
    return current + (b"\n\n" if current and not current.endswith(b"\n\n") else b"") + new


def merged(base: bytes, mine: bytes, theirs: bytes) -> bytes | None:
    """Merge disjoint text edits using actual BASE; overlapping edits remain explicit conflicts."""
    if mine == base:
        return theirs
    if theirs == base or mine == theirs:
        return mine
    try:
        original = base.decode("utf-8").splitlines(keepends=True)
        edits = []
        for label, data in (("mine", mine), ("theirs", theirs)):
            changed = data.decode("utf-8").splitlines(keepends=True)
            for op, i, j, a, b in difflib.SequenceMatcher(None, original, changed, autojunk=False).get_opcodes():
                if op != "equal":
                    edits.append((i, j, changed[a:b], label))
        for i, first in enumerate(edits):
            for second in edits[i + 1:]:
                if first[3] == second[3]:
                    continue
                a, b, value, _ = first
                c, d, other, _ = second
                if max(a, c) <= min(b, d):
                    if (a, b, value) != (c, d, other):
                        return None
        unique = {(a, b, tuple(value)) for a, b, value, _ in edits}
        for a, b, value in sorted(unique, reverse=True):
            original[a:b] = value
        return "".join(original).encode()
    except UnicodeError:
        return None


def preserve_scope(base, mine, theirs):
    local_paths, _ = paths_block(mine)
    new_paths, _ = paths_block(theirs)
    if local_paths and new_paths:
        theirs = theirs.replace(new_paths, local_paths, 1)
    elif local_paths and not new_paths:
        return None  # Removing a scope is a reviewed context-budget change.
    return merged(base, mine, theirs)


def asset(target, source, raw, content=None, ownership="kit-owned", **extra):
    return {"target": installed_path(target), "source": source, "raw": raw,
            "content": raw if content is None else content, "ownership": ownership, **extra}


def render_config(root: Path, template: bytes, permissions: dict | None = None) -> bytes:
    """Bind only the reviewed target root; never grant its parent or home tree."""
    text = (permission_choices.render(template, permissions) if permissions is not None else template).decode("utf-8")
    parsed = tomllib.loads(text)
    workspace = parsed.get("permissions", {}).get("foureyes-workspace", {})
    if not workspace or workspace.get("workspace_roots") or parsed.get("shell_environment_policy", {}).get("set"):
        raise LifecycleError("config template must leave root/Git bindings to lifecycle rendering")
    if sys.platform == "darwin":
        header = "[permissions.foureyes-workspace.filesystem]\n"
        if text.count(header) != 1:
            raise LifecycleError("config template has no unique workspace filesystem table")
        text = text.replace(header, header + '"/Library/Developer/CommandLineTools" = "read"\n', 1)
    # Absolute keys are required here: relative profile roots follow native cwd.
    project = json.dumps(str(root), ensure_ascii=False)
    git_config = json.dumps(str(root / ".codex/gitconfig"), ensure_ascii=False)
    text = text.rstrip() + f'''\n\n[permissions.foureyes-workspace.workspace_roots]
{project} = true

[shell_environment_policy.set]
GIT_CONFIG_GLOBAL = {git_config}
GIT_CONFIG_NOSYSTEM = "1"
TMPDIR = {json.dumps(str(root / ".agents/.runtime/tmp"))}
TMPPREFIX = {json.dumps(str(root / ".agents/.runtime/tmp/zsh"))}
UV_CACHE_DIR = {json.dumps(str(root / ".agents/.runtime/uv"))}
'''
    tomllib.loads(text)
    return text.encode("utf-8")


def build_assets(root: Path, source: Path, options: dict, previous: dict):
    permissions = options.get("permissions", previous.get("options", {}).get("permissions"))
    assets = []
    for rel in source_files(source):
        if rel.startswith((".agents/skills/", ".agents/rules/", ".agents/docs/", ".agents/schemas/", ".agents/tools/",
                           ".codex/agents/", ".codex/hooks/", ".codex/rules/")) and rel != ".agents/rules/INDEX.md":
            if rel == ".agents/tools/lint-board.py" and not options.get("board", previous.get("options", {}).get("board", False)):
                continue
            assets.append(asset(rel, rel, read(source, rel), mode=mode(source, rel)))
        elif rel == ".codex/hooks.json":
            assets.append(asset(rel, rel, read(source, rel), ownership="mixed", mixed_kind="json"))
        elif rel == ".codex/gitconfig":
            assets.append(asset(rel, rel, read(source, rel), ownership="project-owned"))
    for required in (".agents/tools/kit-lifecycle.py", ".agents/tools/kit_lifecycle/engine.py", ".agents/tools/lint-refs.py"):
        if not any(a["target"] == required for a in assets):
            raise LifecycleError(f"missing installed helper: {required}")
    pack_assets, selections, reports = select(root, source, options, previous)
    assets.extend(pack_assets)
    index = read(source, ".agents/rules/INDEX.md")
    for report in reports:
        if "index" in report:
            index += b"\n" + report["index"].encode()
    index_block = MARKERS["markdown"][0].encode() + b"\n" + index + MARKERS["markdown"][1].encode() + b"\n"
    assets.append(asset(".agents/rules/INDEX.md", ".agents/rules/INDEX.md", read(source, ".agents/rules/INDEX.md"),
                        index_block, "mixed", mixed_kind="markdown"))
    snippet = read(source, "AGENTS.snippet.md")
    guidance = permission_choices.guidance(snippet, permissions) if permissions is not None else snippet
    assets.append(asset("AGENTS.md", "AGENTS.snippet.md", snippet, guidance, "mixed", mixed_kind="markdown"))
    config = read(source, ".codex/config.template.toml")
    if read(source, ".codex/gitconfig") is None:
        raise LifecycleError("release missing sandbox Git configuration")
    wrapped = (MARKERS["toml"][0] + "\n").encode() + render_config(root, config, permissions) + (MARKERS["toml"][1] + "\n").encode()
    assets.append(asset(".codex/config.toml", ".codex/config.template.toml", config, wrapped, "mixed", mixed_kind="toml"))
    profile = options.get("profile")
    raw_profile = read(source, ".agents/PROJECT.template.md")
    existing_profile = read(root, ".agents/PROJECT.md")
    if profile is not None and existing_profile is None:
        if "profile_status: ACTIVE" not in profile or re.search(r"<[^>]+>", profile):
            raise LifecycleError("accepted profile must be ACTIVE and contain no template placeholders")
    content = existing_profile if existing_profile is not None else (profile.encode() if profile else raw_profile)
    for heading, edit in options.get("profile_sections", {}).items():
        pattern = re.compile(r"(?ms)^## " + re.escape(heading) + r"\n.*?(?=^## |\Z)")
        match = pattern.search(content.decode())
        if not match or digest(match.group().encode()) != edit.get("before_hash"):
            raise LifecycleError("profile section changed since review")
        if not edit["text"].startswith("## " + heading + "\n"):
            raise LifecycleError("profile section identity mismatch")
        content = pattern.sub(lambda _: edit["text"], content.decode(), count=1).encode()
    assets.append(asset(".agents/PROJECT.md", ".agents/PROJECT.template.md", raw_profile, content, "project-owned",
                        explicit_edit=bool(options.get("profile_sections"))))
    host = options.get("git_host", previous.get("options", {}).get("git_host", "none"))
    if host not in {"github", "gitlab", "none"}:
        raise LifecycleError("git_host must be github, gitlab or none")
    commands = ["commit"] + (["pr"] if host == "github" else ["mr"] if host == "gitlab" else [])
    for name in commands:
        start = f"_kit/templates/commands/{name}"
        for rel in files(source, start):
            assets.append(asset(".agents/skills/" + name + "/" + str(Path(rel).relative_to(start)), rel, read(source, rel)))
        if not any(a["target"] == f".agents/skills/{name}/SKILL.md" for a in assets):
            raise LifecycleError("missing command template")
    local = options.get("local_artifacts", previous.get("options", {}).get("local_artifacts", []))
    for rel in local:
        relative(rel.rstrip("/"))
        if rel.startswith(("!", "/", ".git", ".codex", ".agents/skills", ".agents/tools")) or "\n" in rel:
            raise LifecycleError("invalid local artifact exclusion")
    ignore = (MARKERS["toml"][0] + "\n" + "\n".join(sorted(set(local) | {".agents/.runtime/"})) + "\n" + MARKERS["toml"][1] + "\n").encode()
    assets.append(asset(".gitignore", "artifact-policy", ignore, ignore, "mixed", mixed_kind="toml"))
    targets = [a["target"] for a in assets]
    if len(targets) != len(set(targets)):
        raise LifecycleError("duplicate installed destination")
    return sorted(assets, key=lambda a: a["target"]), selections, reports


def json_mix(base, mine, theirs):
    """Merge JSON objects recursively; append distinct hook entries without replacing user arrays."""
    if mine == base:
        return theirs
    if theirs == base or mine == theirs:
        return mine
    if all(isinstance(x, dict) for x in (base, mine, theirs)):
        out = {}
        missing = object()
        for key in sorted(base.keys() | mine.keys() | theirs.keys()):
            if key not in base and key in mine and key in theirs:
                result = json_mix({}, mine[key], theirs[key])
            else:
                result = json_mix(base.get(key, missing), mine.get(key, missing), theirs.get(key, missing))
            if result is not missing:
                out[key] = result
        return out
    if base == {} and isinstance(mine, list) and isinstance(theirs, list):
        return mine + [x for x in theirs if x not in mine]
    raise LifecycleError("mixed JSON value conflict")


def config_collisions(current: bytes, new: bytes):
    old = tomllib.loads(current.decode())
    proposal = tomllib.loads(new.decode())
    def overlaps(a, b):
        for key in a.keys() & b.keys():
            if not isinstance(a[key], dict) or not isinstance(b[key], dict) or overlaps(a[key], b[key]):
                return True
        return False
    return overlaps(old, proposal)


def plan_install(root: Path, source: Path, operation: str, options: dict) -> dict:
    if set(options) - {"profile", "profile_sections", "packs", "git_host", "board", "local_artifacts", "exclude", "resolutions", "permissions"}:
        raise LifecycleError("unknown lifecycle options")
    previous = load_manifest(root)
    permissions = options.get("permissions", previous.get("options", {}).get("permissions"))
    if "permissions" in options or permissions is not None:
        permissions = permission_choices.normalize(permissions)
    if operation == "update" and read(root, MANIFEST) is None:
        raise LifecycleError("update requires an installed manifest; use bootstrap for a legacy adoption review")
    assets, selections, reports = build_assets(root, source, options, previous)
    version_text = read(source, "_kit/KIT.md").decode()
    version = re.search(r"^kit_version: (.+)$", version_text, re.M)
    if not version:
        raise LifecycleError("release missing kit_version")
    staged = {rel: {"data": encode(read(source, rel)), "mode": mode(source, rel)} for rel in source_files(source)}
    manifest = {"schema_version": 2, "provider": "codex", "kit_version": version.group(1),
                "kit_digest": digest(canonical(staged)), "transform_version": TRANSFORM,
                "files": {}, "excluded": sorted(set(previous.get("excluded", [])) | set(options.get("exclude", []))),
                "packs": selections, "options": {key: options.get(key, previous.get("options", {}).get(key, default))
                for key, default in (("git_host", "none"), ("board", False), ("local_artifacts", []))},
                "activation": "UNVERIFIED; review project trust, overrides, definitions and effective permissions"}
    if previous.get("migration"):
        manifest["migration"] = previous["migration"]
    if permissions is not None:
        manifest["options"]["permissions"] = permissions
    for target in manifest["excluded"]:
        installed_path(target)
    actions, conflicts, bases = [], [], {}
    def conflict(target, source_rel, reason):
        conflicts.append({"target": target, "source": source_rel, "reason": reason})
    for a in assets:
        target, theirs, raw = a["target"], a["content"], a["raw"]
        mine = read(root, target)
        old = previous.get("files", {}).get(target)
        old = old if isinstance(old, dict) else None
        if old and old.get("transform_version", TRANSFORM) not in {TRANSFORM, "claude-codex-plan-v1"}:
            conflict(target, a["source"], "unknown transformation version; manual reconciliation required")
            continue
        if target in manifest["excluded"]:
            if old:
                manifest["files"][target] = {**old, "ownership": "intentionally-excluded"}
            continue
        kind = a.get("mixed_kind")
        resolution = options.get("resolutions", {}).get(target)
        if resolution is not None:
            if (resolution.get("before_hash") != (None if mine is None else digest(mine))
                    or resolution.get("source_hash") != digest(raw)
                    or not resolution.get("evidence") or resolution.get("accepted") is not True
                    or resolution.get("action") not in {"keep-mine", "take-new", "merge"}):
                conflict(target, a["source"], "stale/incomplete explicit resolution")
                continue
        output = theirs
        verdict = "added" if mine is None else "unchanged"
        base = load_blob(root, old) if old else None
        if resolution is not None and kind is None and a["ownership"] == "kit-owned":
            if resolution["action"] == "keep-mine":
                if mine is None:
                    conflict(target, a["source"], "keep-mine needs bytes; use exclude for a deletion")
                    continue
                output = mine
            elif resolution["action"] == "merge":
                if not isinstance(resolution.get("content"), str):
                    raise LifecycleError("manual merge needs exact reviewed content")
                output = resolution["content"].encode()
            verdict = "resolved-" + resolution["action"]
        elif resolution is not None:
            conflict(target, a["source"], "resolve only addressed mixed sections/project facts through their scoped review")
            continue
        elif a["ownership"] == "project-owned":
            if mine is not None and not a.get("explicit_edit"):
                output, verdict = mine, "project-owned"
        elif kind in MARKERS:
            local = managed(mine, kind)
            if old is None:
                if local is not None:
                    conflict(target, a["source"], "existing unmanaged block; ownership unknown")
                    continue
                if kind == "toml" and target.endswith(".toml") and mine and config_collisions(mine, theirs):
                    conflict(target, a["source"], "existing TOML keys overlap proposed managed keys")
                    continue
                output = splice(mine, theirs, kind)
            else:
                if base is None:
                    conflict(target, a["source"], "missing/corrupt BASE bytes for managed block")
                    continue
                if local is None:
                    conflict(target, a["source"], "managed block deleted locally")
                    continue
                combined = merged(base, local, theirs)
                if combined is None:
                    conflict(target, a["source"], "both-changed managed block")
                    continue
                output = splice(mine, combined, kind)
        elif kind == "json":
            if old is None:
                try:
                    output = canonical(json_mix({}, json.loads(mine or b"{}"), json.loads(theirs)))
                except LifecycleError:
                    conflict(target, a["source"], "existing JSON keys overlap")
                    continue
            else:
                if base is None:
                    conflict(target, a["source"], "missing/corrupt JSON BASE")
                    continue
                try:
                    output = canonical(json_mix(json.loads(base), json.loads(mine or b"{}"), json.loads(theirs)))
                except LifecycleError:
                    conflict(target, a["source"], "both-changed JSON value")
                    continue
        elif old is None:
            if mine is not None:
                # Identical bytes do not establish ownership of a project-created file.
                conflict(target, a["source"], "project-owned destination collision")
                continue
        elif mine is None:
            conflict(target, a["source"], "owned file deleted locally; explicitly exclude or restore")
            continue
        elif base is None:
            if mine != theirs:
                conflict(target, a["source"], "hash-only/missing/corrupt BASE; manual reconciliation required")
                continue
        else:
            output = (preserve_scope(base, mine, theirs) if "/rules/" in target and target.endswith(".md")
                      else merged(base, mine, theirs))
            if output is None:
                conflict(target, a["source"], "both-changed content")
                continue
            verdict = "kept-yours" if output == mine and mine != theirs else "merged" if output != theirs else "updated"
        base_mode = a.get("mode", 0o644)
        if base_mode is None:
            base_mode = 0o644
        output_mode = mode(root, target) if mine is not None else base_mode
        entry = {"ownership": a["ownership"], "provider": "codex", "kit_version": manifest["kit_version"],
                 "source_provider": "codex", "source_path": a["source"], "source_name": a.get("source_name", Path(a["source"]).name),
                 "pack": a.get("pack"), "transform_version": TRANSFORM,
                 "source_hash": digest(raw), "source_blob": f".agents/.kit-base/{digest(raw)}",
                 "base_hash": digest(theirs), "base_blob": f".agents/.kit-base/{digest(theirs)}", "base_mode": base_mode,
                 "installed_hash": digest(output), "installed_mode": output_mode}
        if kind:
            entry["managed_sections"] = ["feature-flow-kit"] if kind != "json" else sorted(json.loads(theirs))
            entry["mixed_kind"] = kind
        if old and old.get("migration"):
            entry["migration"] = old["migration"]
        if old and "original_blob" in old:
            entry["original_blob"], entry["original_hash"] = old["original_blob"], old["original_hash"]
            entry["original_mode"] = old.get("original_mode")
        else:
            entry["original_blob"] = None if mine is None else f".agents/.kit-base/{digest(mine)}"
            entry["original_hash"] = None if mine is None else digest(mine)
            entry["original_mode"] = mode(root, target)
            if mine is not None:
                bases[digest(mine)] = encode(mine)
        if target == ".codex/config.toml":
            try:
                parsed = tomllib.loads(output.decode())
            except tomllib.TOMLDecodeError:
                conflict(target, a["source"], "merged TOML overlaps local settings; explicit reconciliation required")
                continue
            expected = tomllib.loads(theirs.decode())
            if "permissions" in options:
                try:
                    permission_choices.check_config(output, permissions, theirs)
                except (LifecycleError, TypeError, AttributeError, ValueError):
                    conflict(target, a["source"], "local config conflicts with the reviewed permission choices")
                    continue
            # A managed block is not a table namespace; verify its keys survived placement.
            if not all(key in parsed for key in expected):
                conflict(target, a["source"], "managed TOML placement shadows required root keys")
                continue
        manifest["files"][target] = entry
        bases[digest(theirs)], bases[digest(raw)] = encode(theirs), encode(raw)
        if mine != output:
            actions.append({"target": target, "before": snapshot(root, target), "after": encode(output),
                            "after_mode": output_mode, "verdict": verdict})
    active_targets = {a["target"] for a in assets}
    # A stale pending review must preserve the already installed pack until reconciliation.
    pending_packs = {r["pack"] for r in reports if r.get("selected") and r.get("status") != "SELECTED"}
    for target, old in previous.get("files", {}).items():
        if target in active_targets:
            continue
        if target in manifest["excluded"] or old.get("pack") in pending_packs or old.get("ownership") == "project-owned":
            manifest["files"][target] = old
            continue
        mine = read(root, target)
        base = load_blob(root, old)
        if mine is None:
            continue
        if base is None or mine != base or mode(root, target) != old.get("base_mode"):
            conflict(target, old.get("source_path"), "removed upstream/selection with local adaptation or unavailable BASE")
            continue
        actions.append({"target": target, "before": snapshot(root, target), "after": None,
                        "after_mode": None, "verdict": "removed"})
    for report in reports:
        if report.get("selected") and (report.get("status") == "PENDING" or any(
            review["status"] == "PENDING" for review in report["reviews"].values())):
            conflict(f"pack:{report['pack']}", "_kit/rules-library/" + report["pack"], "pending or stale accepted pack/rule review")
    # Observe guidance shadows without reading native/home stores or their contents.
    manifest["activation"] = "UNVERIFIED; root override " + ("present" if checked(root, "AGENTS.override.md").exists() else "absent") + "; review nested guidance, project trust, definitions and effective permissions"
    manifest_bytes = canonical(manifest)
    if manifest_bytes != read(root, MANIFEST):
        actions.append({"target": MANIFEST, "before": snapshot(root, MANIFEST), "after": encode(manifest_bytes),
                        "after_mode": mode(root, MANIFEST) or 0o644, "verdict": "state"})
    result = {"schema_version": 1, "operation": operation, "project": str(root), "source": str(source),
              "options": options, "actions": sorted(actions, key=lambda x: (x["target"] == MANIFEST, x["target"])),
              "conflicts": conflicts, "packs": reports, "bases": bases, "staged": staged,
              "manifest_before": snapshot(root, MANIFEST)}
    result["plan_hash"] = digest(canonical(result))
    return result


def original(root, entry):
    if entry.get("original_blob") is None and entry.get("original_hash") is None:
        return None
    data = load_blob(root, entry, "original")
    if data is None:
        raise LifecycleError("missing original mixed-file bytes")
    return data


def subtract_json(current, base, old):
    missing = object()
    def remove(mine, theirs, before):
        if mine == theirs:
            return before
        if isinstance(mine, dict) and isinstance(theirs, dict):
            out = dict(mine)
            for key, value in theirs.items():
                if key not in mine:
                    raise LifecycleError("owned JSON key removed locally")
                result = remove(mine[key], value, before.get(key, missing) if isinstance(before, dict) else missing)
                if result is missing:
                    out.pop(key, None)
                else:
                    out[key] = result
            return out
        if isinstance(mine, list) and isinstance(theirs, list):
            if any(x not in mine for x in theirs):
                raise LifecycleError("owned JSON entries changed locally")
            retained = [x for x in mine if x not in theirs]
            prior = before if isinstance(before, list) else []
            return prior + [x for x in retained if x not in prior]
        raise LifecycleError("modified owned JSON value")
    result = remove(current, base, old)
    return {} if result is missing else result


def plan_teardown(root: Path) -> dict:
    manifest = load_manifest(root)
    actions, conflicts = [], []
    retained = {}
    for target, entry in sorted(manifest["files"].items()):
        mine = read(root, target)
        if entry.get("ownership") in {"project-owned", "intentionally-excluded"} or target in manifest.get("excluded", []):
            continue
        if mine is None:
            continue
        base = load_blob(root, entry)
        try:
            if base is None:
                raise LifecycleError("missing/corrupt BASE")
            kind = entry.get("mixed_kind")
            if kind in MARKERS:
                if managed(mine, kind) != base:
                    raise LifecycleError("modified owned block")
                prior = original(root, entry)
                output = splice(mine, managed(prior, kind), kind)
                if mine == splice(prior, base, kind):
                    output = prior
            elif kind == "json":
                prior = original(root, entry)
                result = subtract_json(json.loads(mine), json.loads(base), json.loads(prior or b"{}"))
                output = prior if json.loads(mine) == json.loads(base) and not prior else canonical(result)
            else:
                if mine != base or mode(root, target) != entry.get("base_mode"):
                    raise LifecycleError("modified owned file/mode")
                output = original(root, entry)
            if output == b"":
                output = None
            actions.append({"target": target, "before": snapshot(root, target), "after": encode(output),
                            "after_mode": entry.get("original_mode") or mode(root, target), "verdict": "restore" if output else "remove"})
        except LifecycleError as exc:
            conflicts.append({"target": target, "source": entry.get("source_path"), "reason": str(exc)})
            retained[target] = entry
    if not conflicts and read(root, MANIFEST) is not None:
        actions.append({"target": MANIFEST, "before": snapshot(root, MANIFEST), "after": None,
                        "after_mode": None, "verdict": "remove-state"})
    result = {"schema_version": 1, "operation": "teardown", "project": str(root), "actions": actions,
              "conflicts": conflicts, "bases": {}, "staged": {}, "manifest_before": snapshot(root, MANIFEST)}
    result["plan_hash"] = digest(canonical(result))
    return result


def transaction_path(identifier):
    if not re.fullmatch(r"[a-f0-9]{32}", identifier):
        raise LifecycleError("invalid transaction id")
    return f".agents/.kit-backups/{identifier}"


def apply(root: Path, plan: dict) -> dict:
    if plan["project"] != str(root) or plan["conflicts"]:
        raise LifecycleError("plan has conflicts or a different project")
    if snapshot(root, MANIFEST) != plan["manifest_before"]:
        raise LifecycleError("stale manifest")
    for action in plan["actions"]:
        installed_path(action["target"])
        if snapshot(root, action["target"]) != action["before"]:
            raise LifecycleError(f"stale target: {action['target']}")
    if not plan["actions"]:
        return {"status": "unchanged", "transaction": None}
    identifier = uuid.uuid4().hex
    folder = transaction_path(identifier)
    journal = {"schema_version": 1, "id": identifier, "status": "PREPARED", "plan": plan,
               "records": [], "staged": [], "created_directories": []}
    # Write every preimage and the complete journal before the first installed-path mutation.
    for action in plan["actions"]:
        data = read(root, action["target"])
        backup = folder + "/files/" + action["target"]
        journal["records"].append({"action": action, "backup": backup if data is not None else None,
                                   "before_data": encode(data), "before_hash": action["before"]["hash"], "done": False})
        parent = checked(root, action["target"]).parent
        while parent != root and not parent.exists():
            rel = parent.relative_to(root).as_posix()
            if rel not in journal["created_directories"]:
                journal["created_directories"].append(rel)
            parent = parent.parent
    for rel, item in plan["staged"].items():
        destination = f".agents/.kit-incoming/{identifier}/codex/{relative(rel)}"
        journal["staged"].append({"path": destination, "hash": digest(decode(item["data"])), "mode": item["mode"]})
    try:
        write(root, folder + "/journal.json", canonical(journal), 0o600)
        return resume(root, identifier)
    except (OSError, ValueError) as exc:
        raise InterruptedTransaction(identifier) from exc


def resume(root: Path, identifier: str) -> dict:
    folder = transaction_path(identifier)
    journal = json.loads(read(root, folder + "/journal.json"))
    if journal["status"] == "ROLLED_BACK":
        raise LifecycleError("transaction already rolled back")
    # Check the entire write set before recovery changes any installed path.
    for record in journal["records"]:
        action = record["action"]
        installed_path(action["target"])
        after_data = decode(action["after"])
        after = {"hash": None if after_data is None else digest(after_data),
                 "mode": None if after_data is None else action["after_mode"]}
        current = snapshot(root, action["target"])
        if current != after and (current != action["before"] or record["done"]):
            raise LifecycleError("recovery conflict/later edit")
    if journal["status"] == "PREPARED":
        # Recovery can complete a crash during snapshot/staging/BASE storage before target writes.
        for record in journal["records"]:
            target = installed_path(record["action"]["target"])
            data = decode(record["before_data"])
            if (None if data is None else digest(data)) != record["before_hash"]:
                raise LifecycleError("invalid journal preimage")
            if data is not None:
                expected_path = folder + "/files/" + target
                if record["backup"] != expected_path:
                    raise LifecycleError("invalid journal backup path")
                existing = read(root, expected_path)
                if existing is not None and existing != data:
                    raise LifecycleError("corrupt recovery preimage")
                if existing is None:
                    write(root, expected_path, data, record["action"]["before"]["mode"])
        for rel, item in journal["plan"]["staged"].items():
            destination = f".agents/.kit-incoming/{identifier}/codex/{relative(rel)}"
            data = decode(item["data"])
            current = read(root, destination)
            if current is not None and (current != data or mode(root, destination) != item["mode"]):
                raise LifecycleError("modified transaction staging; recovery conflict")
            if current is None:
                write(root, destination, data, item["mode"])
        for sha, data in journal["plan"]["bases"].items():
            if digest(decode(data)) != sha:
                raise LifecycleError("invalid planned BASE")
            blob(root, decode(data))
    for record in journal["records"]:
        action = record["action"]
        installed_path(action["target"])
        current = snapshot(root, action["target"])
        after_data = decode(action["after"])
        after = {"hash": None if after_data is None else digest(after_data), "mode": None if after_data is None else action["after_mode"]}
        if current == after:
            record["done"] = True
        elif current == action["before"] and not record["done"]:
            write(root, action["target"], after_data, action["after_mode"] or 0o644)
            record["done"] = True
        else:
            raise LifecycleError(f"recovery conflict/later edit: {action['target']}")
        write(root, folder + "/journal.json", canonical(journal), 0o600)
    journal["status"] = "APPLIED"
    write(root, folder + "/journal.json", canonical(journal), 0o600)
    if journal["plan"].get("operation") == "rollback":
        original_folder = transaction_path(journal["plan"]["rollback_id"])
        original_journal = json.loads(read(root, original_folder + "/journal.json"))
        original_journal["status"] = "ROLLED_BACK"
        write(root, original_folder + "/journal.json", canonical(original_journal), 0o600)
    return {"status": "applied", "transaction": identifier, "changed": len(journal["records"]),
            "cleanup": "preview owned staging with cleanup after verification; BASE and snapshots persist"}


def rollback_plan(root: Path, identifier: str) -> dict:
    folder = transaction_path(identifier)
    journal = json.loads(read(root, folder + "/journal.json"))
    actions, conflicts = [], []
    for record in reversed(journal["records"]):
        forward = record["action"]
        target = installed_path(forward["target"])
        current = read(root, target)
        if record["backup"] not in {None, folder + "/files/" + target}:
            raise LifecycleError("invalid rollback preimage path")
        before = read(root, record["backup"]) if record["backup"] else None
        if before is None and record.get("before_data") is not None:
            before = decode(record["before_data"])
        if (None if before is None else digest(before)) != record["before_hash"]:
            raise LifecycleError("corrupt recovery preimage")
        expected = decode(forward["after"])
        if snapshot(root, target) == forward["before"]:
            continue
        if current == expected and mode(root, target) == (forward["after_mode"] if expected is not None else None):
            output = before
        else:
            # Later edits outside a mixed block survive; edits to the block itself conflict.
            output = None
            if target in {"AGENTS.md", ".gitignore", ".agents/rules/INDEX.md", ".codex/config.toml"}:
                kind = "toml" if target in {".gitignore", ".codex/config.toml"} else "markdown"
                if (mode(root, target) == forward["after_mode"]
                        and managed(expected, kind) is not None
                        and managed(current, kind) == managed(expected, kind)):
                    output = splice(current, managed(before, kind), kind)
            if output is None:
                conflicts.append({"target": target, "reason": "later user edit/mode; preserved"})
                continue
        actions.append({"target": target, "before": snapshot(root, target), "after": encode(output),
                        "after_mode": forward["before"]["mode"] or 0o644, "verdict": "rollback"})
    actions.sort(key=lambda action: action["target"] == MANIFEST)
    result = {"schema_version": 1, "operation": "rollback", "project": str(root), "rollback_id": identifier,
              "actions": actions, "conflicts": conflicts, "bases": {}, "staged": {}, "manifest_before": snapshot(root, MANIFEST)}
    result["plan_hash"] = digest(canonical(result))
    return result


def cleanup_plan(root: Path, identifier: str) -> dict:
    journal = json.loads(read(root, transaction_path(identifier) + "/journal.json"))
    if journal["status"] not in {"APPLIED", "ROLLED_BACK"}:
        raise LifecycleError("cannot clean incomplete transaction")
    actions, conflicts = [], []
    for entry in journal["staged"]:
        rel = relative(entry["path"])
        if not rel.startswith(f".agents/.kit-incoming/{identifier}/codex/"):
            raise LifecycleError("invalid staged ownership")
        current = read(root, rel)
        if current is None:
            continue
        if digest(current) != entry["hash"] or mode(root, rel) != entry["mode"]:
            conflicts.append({"target": rel, "reason": "modified staged file; preserved"})
        else:
            actions.append({"target": rel, "before": snapshot(root, rel), "after": None, "after_mode": None, "verdict": "cleanup"})
    result = {"operation": "cleanup", "project": str(root), "cleanup_id": identifier,
              "actions": actions, "conflicts": conflicts}
    result["plan_hash"] = digest(canonical(result))
    return result


def clean(root: Path, plan: dict):
    if plan["conflicts"]:
        raise LifecycleError("cleanup conflicts")
    for action in plan["actions"]:
        if snapshot(root, action["target"]) != action["before"]:
            raise LifecycleError("stale cleanup target")
    for action in plan["actions"]:
        write(root, action["target"], None)
        parent = checked(root, action["target"]).parent
        boundary = checked(root, f".agents/.kit-incoming/{plan['cleanup_id']}")
        while parent.is_relative_to(boundary):
            try:
                parent.rmdir()
            except OSError:
                break
            if parent == boundary:
                break
            parent = parent.parent
    return {"status": "cleaned", "removed": len(plan["actions"])}
