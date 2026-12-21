"""Read-only migration inventory, conservative transforms and reproducible plans."""
from __future__ import annotations

import json
import os
import re
import tomllib
from pathlib import Path

from .engine import MARKERS, load_manifest, managed, merged, preserve_scope, render_config, source_files, splice
from .packs import load_packs
from . import permission_choices
from .safety import (LifecycleError, canonical, checked, digest, installed_path,
                     load_blob, mode, read, relative, safe_name, snapshot)

TRANSFORM = "claude-codex-plan-v1"
SOURCE_DIRS = ("skills", "rules", "agents", "hooks", "docs", "schemas", "output-styles", "commands")
TARGET_DIRS = (".agents/skills", ".agents/rules", ".agents/docs", ".agents/schemas", ".agents/tools",
               ".codex/agents", ".codex/hooks", ".codex/rules")
REQUIRED = (".agents/tools/kit-lifecycle.py", ".agents/tools/lint-refs.py",
            ".agents/tools/migrate-kit.py", ".agents/tools/kit_lifecycle/migration.py",
            ".agents/tools/kit_lifecycle/migration_apply.py",
            ".agents/tools/kit_lifecycle/__init__.py", ".agents/tools/kit_lifecycle/engine.py",
            ".agents/tools/kit_lifecycle/safety.py", ".agents/tools/kit_lifecycle/packs.py",
            ".agents/tools/kit_lifecycle/permission_choices.py",
            ".codex/hooks/common.py", ".codex/hooks/policy.py", ".codex/hooks/dispatch.py",
            ".codex/hooks/request_policy.py", ".codex/hooks/shell_input.py",
            ".codex/hooks/advisory.py", ".codex/hooks/skill_hint.py", ".codex/hooks/policy.json", ".codex/hooks/automation.json",
            ".codex/gitconfig",
            ".agents/docs/agent-dispatch.md", ".agents/schemas/finding.schema.json")


def output_path(path, project, release, payload, existing=False):
    if not path.is_absolute() or ".." in path.parts:
        raise LifecycleError("output must be absolute without traversal")
    for part in path.parts[1:]:
        relative(part)
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise LifecycleError("symlinked output")
    if any(path == root or path.is_relative_to(root) for root in (project, release, payload, payload.parent / "claude")):
        raise LifecycleError("output inside input tree")
    if not path.parent.is_dir() or (not existing and path.exists()) or (existing and not path.is_file()):
        raise LifecycleError("external input/output requires existing parent and appropriate filename")
    return path


def collect(root, starts, singles):
    """Only named runtime directories; excluded/private stores are never opened."""
    found, issues = set(), []
    blocked = {"node_modules", "vendor", ".venv", "venv", "__pycache__", ".cache",
               ".kit-base", ".kit-backups", ".kit-incoming", "_kit", "chats", "memories", "conversations"}
    def failure(error):
        raise OSError("inventory directory unreadable")
    for start in starts:
        folder = checked(root, start)
        if not folder.exists():
            continue
        if not folder.is_dir():
            raise LifecycleError("runtime directory is not a directory")
        for directory, dirs, names in os.walk(folder, followlinks=False, onerror=failure):
            base = Path(directory)
            kept = []
            for name in sorted(dirs):
                if not safe_name(name) or name in blocked:
                    continue
                rel = (base / name).relative_to(root).as_posix()
                if (base / name).is_symlink():
                    issues.append(rel)
                else:
                    kept.append(name)
            dirs[:] = kept
            for name in sorted(names):
                if not safe_name(name) or name in blocked:
                    continue
                rel = (base / name).relative_to(root).as_posix()
                if (base / name).is_symlink():
                    issues.append(rel)
                else:
                    read(root, rel)  # also rejects hard links, FIFOs and devices
                    found.add(rel)
    for rel in singles:
        if read(root, rel) is not None:
            found.add(rel)
    return sorted(found), sorted(issues)


def path_transform(data):
    """Translate addressed kit paths only; commands and shell syntax are not rewritten."""
    return data.replace(b".claude/", b".agents/").replace(b"CLAUDE.md", b"AGENTS.md")


def review_key(action, kit_digest):
    """Retain addressed reviews only while their source and generation inputs match."""
    fields = ("source", "target", "release", "transform_id", "source_before",
              "source_base_hash", "source_base_mode", "release_hash", "dependencies", "policy")
    return digest(canonical({"kit_digest": kit_digest, **{k: action[k] for k in fields}}))


def inventory_plan(root, source, material=None, options=None):
    options = {} if options is None else options
    if not isinstance(options, dict) or set(options) - {"permissions"}:
        raise LifecycleError("migration options support only reviewed permissions")
    options = {"permissions": permission_choices.normalize(options["permissions"])} if "permissions" in options else {}
    source_paths, source_links = collect(root, tuple(".claude/" + d for d in SOURCE_DIRS),
        (".claude/PROJECT.md", ".claude/.kit-manifest.json", ".claude/settings.json", ".claude/settings.local.json", "CLAUDE.md"))
    target_paths, target_links = collect(root, TARGET_DIRS,
        (".agents/PROJECT.md", ".agents/.kit-manifest.json", ".codex/config.toml", ".codex/gitconfig", ".codex/hooks.json", "AGENTS.md", "AGENTS.override.md"))
    release_paths = source_files(source)
    release_snapshots = {p: snapshot(source, p) for p in release_paths}
    release_digest = digest(canonical(release_snapshots))
    version = re.search(rb"(?m)^kit_version: (.+)$", read(source, "_kit/KIT.md"))
    if not version:
        raise LifecycleError("missing release version")
    previous = load_manifest(root)
    effective_permissions = options.get("permissions", previous.get("options", {}).get("permissions"))
    state_snapshots = {}
    for old in previous.get("files", {}).values():
        lineage = old.get("migration", {})
        for entry in (old, lineage):
            for field, rel in entry.items():
                if field.endswith("_blob") and rel is not None:
                    if not isinstance(rel, str) or not re.fullmatch(r"\.agents/\.kit-base/[a-f0-9]{64}", rel):
                        raise LifecycleError("invalid state blob path")
                    state_snapshots[rel] = snapshot(root, rel)
    raw_manifest = read(root, ".claude/.kit-manifest.json")
    manifest = json.loads(raw_manifest) if raw_manifest else {}
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files", {}), dict):
        raise ValueError("invalid source manifest")
    if not isinstance(manifest.get("excluded", []), list):
        raise ValueError("invalid source exclusions")
    baseline_root = source.parent / "claude"
    baseline = baseline_root if all(checked(source.parent, "claude/" + p).is_file()
        for p in ("_kit/KIT.md", "PROJECT.template.md", "settings.template.json", "CLAUDE.snippet.md")) else None
    baseline_snapshots = {}
    pack_mappings = {}
    for name, pack in sorted(load_packs(source).items()):
        folder = f"_kit/rules-library/{name}/agents/"
        for rel in release_paths:
            if not rel.startswith(folder):
                continue
            local = rel.removeprefix(folder)
            if local.startswith("rules/"):
                key = "rules/" + Path(local).name
                target = f".agents/rules/{name}/" + Path(local).name
                origin = f"_kit/rules-library/{name}/claude/rules/" + Path(local).name
            elif local.startswith("skills/"):
                parts = local.split("/")
                row = next((r for r in pack.get("skills", []) if r["name"] == parts[1]), None)
                if row is None:
                    continue
                key = "skills/" + row["source_name"] + "/" + "/".join(parts[2:])
                target = ".agents/" + local
                origin = f"_kit/rules-library/{name}/claude/" + key
            else:
                continue
            pack_mappings.setdefault(key, []).append((rel, target, origin, name))
    actions, proposed, contents = [], {}, []
    source_known = bool(isinstance(manifest.get("kit_version"), str) and manifest.get("kit_version") and manifest.get("files") and baseline)
    verified_count = 0

    def add(src, target, incoming=None, ownership="kit-owned", decision=None, reason="verified-release", release=None,
            base=None, source_base_mode=None, dependencies=(), policy=None, transform=TRANSFORM, upstream=None):
        if target:
            installed_path(target)
        actual = read(root, src) if src else None
        mine = read(root, target) if target else None
        old = previous.get("files", {}).get(target, {})
        if old.get("base_mode") is not None and (type(old["base_mode"]) is not int or not 0 <= old["base_mode"] <= 0o7777):
            raise ValueError("invalid target BASE mode")
        target_base = load_blob(root, old) if old else None
        if target in previous.get("excluded", []) or old.get("ownership") == "intentionally-excluded":
            decision, ownership, reason = "preserve", "intentionally-excluded", "target-exclusion"
        upstream = incoming if upstream is None else upstream
        if decision is None:
            if old.get("transform_version") not in {None, "codex-install-v1", TRANSFORM}:
                decision, reason = "conflict", "unknown-target-transform"
            elif mine is None and old:
                decision, reason = "conflict", "owned-target-deleted"
            elif mine is None:
                decision = "create"
            elif mine == incoming:
                decision, reason = "preserve", "already-equal"
            elif ownership == "project-owned" and old.get("transform_version") != TRANSFORM:
                decision, reason = "conflict", "existing-project-facts-differ"
            elif target in previous.get("files", {}):
                old_base = target_base
                if old.get("transform_version") not in {"codex-install-v1", TRANSFORM}:
                    decision, reason = "conflict", "unknown-target-transform"
                elif old_base is None:
                    decision, reason = "conflict", "missing-or-corrupt-target-base"
                else:
                    if ownership == "mixed" and target in {"AGENTS.md", ".agents/rules/INDEX.md"}:
                        local, new = managed(mine, "markdown"), managed(incoming, "markdown")
                        result = merged(old_base, local, new) if local is not None and new is not None else None
                        result = splice(mine, result, "markdown") if result is not None else None
                    else:
                        result = (preserve_scope(old_base, mine, incoming) if "/rules/" in target and target.endswith(".md")
                                  else merged(old_base, mine, incoming))
                    if result is None:
                        decision, reason = "conflict", "overlapping-target-changes"
                    else:
                        incoming = result
                        decision, reason = ("preserve", "local-target-changes") if result == mine else ("merge", "content-base-merge")
            else:
                decision, reason = "conflict", "unowned-target-collision"
        if target in proposed:
            decision, reason = "conflict", "multiple-source-destination"
            for prior in actions:
                if prior["target"] == target:
                    prior["decision"], prior["reason"] = "conflict", reason
        if target:
            proposed[target] = incoming
        entry = {"source": src, "target": target, "release": release, "transform_id": transform,
                 "ownership": ownership, "decision": decision, "reason": reason,
                 "source_before": snapshot(root, src) if src else {"hash": None, "mode": None},
                 "target_before": snapshot(root, target) if target else {"hash": None, "mode": None},
                 "source_base_hash": None if base is None else digest(base),
                 "source_base_mode": source_base_mode,
                 "target_base_hash": None if target_base is None else digest(target_base),
                 "target_base_mode": old.get("base_mode") if target_base is not None else None,
                 "release_hash": release_snapshots.get(release, {}).get("hash"),
                 "output_hash": None if incoming is None else digest(incoming),
                 "output_mode": mode(root, target) if mine is not None else (mode(source, release) if release else (mode(root, src) if src else None)),
                 "dependencies": sorted(set(dependencies)), "policy": policy}
        actions.append(entry)
        contents.append((entry, incoming, upstream, base))
        return entry

    for rel in sorted(set(source_links + target_links)):
        add(None, None, decision="manual", reason="symlink-runtime-artifact", policy={"path": rel})
    if not source_paths:
        add(None, None, decision="manual", reason="source-absent")
    if not source_known:
        add(".claude/.kit-manifest.json" if raw_manifest else None, None, decision="manual", reason="source-kit-version-unknown")
    for required in REQUIRED:
        if required not in release_paths:
            add(None, required, decision="conflict", reason="missing-referenced-helper", release=required)

    mapped = set()
    for rel in manifest.get("files", {}):
        relative(rel)
        if ".claude/" + rel not in source_paths and rel not in manifest.get("excluded", []):
            target = ".agents/" + rel
            if rel.startswith(("agents/", "hooks/")):
                target = ".codex/" + (str(Path(rel).with_suffix(".toml")) if rel.startswith("agents/") else rel)
            if target in release_paths:
                add(None, target, decision="manual", reason="missing-source-owned-artifact")
                mapped.add(target)
    for rel in manifest.get("excluded", []):
        relative(rel)
        target = ".agents/" + rel
        if rel.startswith(("agents/", "hooks/")):
            target = ".codex/" + (str(Path(rel).with_suffix(".toml")) if rel.startswith("agents/") else rel)
        if target in release_paths:
            add(None, target, ownership="intentionally-excluded", decision="preserve", reason="source-exclusion")
            mapped.add(target)
    for src in source_paths:
        rel = src.removeprefix(".claude/")
        if src in {".claude/.kit-manifest.json", ".claude/settings.json", ".claude/settings.local.json"}:
            continue
        data = read(root, src)
        if src == "CLAUDE.md":
            add(src, None, decision="manual", ownership="mixed", reason="root-source-policy-review")
            continue
        if rel.startswith("commands/"):
            # Preserve project command behavior separately from native operator wrappers.
            excluded = rel in manifest.get("excluded", [])
            add(src, None, decision="preserve" if excluded else "manual",
                ownership="intentionally-excluded" if excluded else "project-owned",
                reason="source-exclusion" if excluded else "source-command-policy-review")
            continue
        if rel == "PROJECT.md":
            behavior = any(token in data for token in (b".claude/hooks/", b".claude/agents/", b"$CLAUDE", b"$ARGUMENTS", b"~/.claude"))
            add(src, ".agents/PROJECT.md", path_transform(data), "project-owned", decision="manual" if behavior else None,
                release=".agents/PROJECT.template.md", reason="profile-behavior-review" if behavior else "addressed-profile-paths")
            mapped.add(".agents/PROJECT.md")
            continue
        release = ".agents/" + rel
        origin, pack_name = rel, None
        if rel.startswith("agents/"):
            release = ".codex/" + str(Path(rel).with_suffix(".toml"))
        elif rel.startswith("hooks/"):
            release = ".codex/" + rel
        elif rel == "output-styles/review.md":
            release = ".agents/docs/review-output.md"
        target = release
        old = manifest.get("files", {}).get(rel)
        sha = old if isinstance(old, str) else old.get("base_hash") if isinstance(old, dict) else None
        pack_candidates = pack_mappings.get(rel, [])
        matching = []
        if baseline and sha:
            for candidate in pack_candidates:
                raw = read(baseline, candidate[2])
                if raw is not None:
                    baseline_snapshots[candidate[2]] = snapshot(baseline, candidate[2])
                    if digest(raw) == sha:
                        matching.append(candidate)
        if len(matching) == 1:
            release, target, origin, pack_name = matching[0]
        elif release not in release_paths and len(pack_candidates) == 1:
            release, target, origin, pack_name = pack_candidates[0]
        base = read(baseline, origin) if baseline and rel.startswith(SOURCE_DIRS) else None
        if baseline and base is not None:
            baseline_snapshots[origin] = snapshot(baseline, origin)
        verified = base is not None and sha == digest(base)
        verified_count += int(verified)
        source_known = source_known and (verified or sha is None)
        if rel in manifest.get("excluded", []):
            if target in mapped:
                continue
            add(src, target if target in release_paths else None, ownership="intentionally-excluded", decision="preserve", reason="source-exclusion")
            mapped.add(target)
        elif pack_name:
            add(src, target, path_transform(data), "project-owned", decision="manual", reason="pack-policy-and-routing-review", release=release, base=base if verified else None, source_base_mode=mode(baseline, origin) if verified else None,
                dependencies=(f"_kit/rules-library/{pack_name}/pack.yaml", f"_kit/rules-library/{pack_name}/AGENTS.md", ".agents/rules/INDEX.md"))
            mapped.add(target)
        elif release in release_paths and verified:
            incoming = read(source, release)
            if data != base:
                if rel.startswith(("hooks/", "agents/")):
                    add(src, target, ownership="mixed", decision="manual", reason="adapted-behavior-review", release=release, base=base, source_base_mode=mode(baseline, origin))
                    mapped.add(target)
                    continue
                incoming = merged(base, data, incoming)
                if incoming is None:
                    add(src, target, decision="conflict", reason="source-adaptation-overlap", release=release, base=base, source_base_mode=mode(baseline, origin))
                    mapped.add(target)
                    continue
            add(src, target, incoming, release=release, base=base, source_base_mode=mode(baseline, origin), reason="source-adaptations-preserved" if data != base else "verified-source-mapping")
            mapped.add(target)
        elif rel.startswith("rules/") and rel.endswith(".md"):
            # Keep custom scope/body; explicit INDEX review is required for native routing.
            add(src, target, path_transform(data), "project-owned", decision="manual", reason="project-rule-routing-review")
            mapped.add(target)
        else:
            add(src, target if rel.startswith(("skills/", "agents/", "hooks/", "docs/", "schemas/")) else None, decision="manual", ownership="project-owned", reason="unknown-or-unverified-source-artifact", release=release if release in release_paths else None, base=base if verified else None, source_base_mode=mode(baseline, origin) if verified else None)
            mapped.add(target)

    for rel in release_paths:
        if rel in mapped or rel in {".codex/hooks.json", ".agents/rules/INDEX.md"}:
            continue
        if rel.startswith((".agents/skills/", ".agents/rules/", ".agents/docs/", ".agents/schemas/", ".agents/tools/", ".codex/agents/", ".codex/hooks/", ".codex/rules/")):
            incoming, decision, reason = read(source, rel), None, "verified-release-dependency"
            if rel.endswith(".rules") or rel == ".codex/hooks/policy.json":
                mine = read(root, rel)
                incoming = mine if mine is not None else incoming
                decision, reason = ("preserve", "preserve-target-policy") if mine is not None else ("manual", "permission-definition-review")
            add(None, rel, incoming, decision=decision, release=rel, reason=reason)
        elif rel.startswith("_kit/templates/commands/"):
            parts = rel.split("/")
            name = parts[3]
            command = f".claude/commands/{name}.md"
            has_command = command in source_paths and f"commands/{name}.md" not in manifest.get("excluded", [])
            if name == "commit" or has_command or any(p.startswith(f".claude/skills/{name}/") for p in source_paths):
                target = ".agents/skills/" + "/".join(parts[3:])
                if target not in mapped:
                    add(None, target, read(source, rel), release=rel, reason="verified-command-bundle")
    for target, rel, kind in (("AGENTS.md", "AGENTS.snippet.md", "markdown"), (".agents/rules/INDEX.md", ".agents/rules/INDEX.md", "markdown")):
        incoming = read(source, rel)
        if target == "AGENTS.md" and effective_permissions is not None:
            incoming = permission_choices.guidance(incoming, effective_permissions)
        if target.endswith("INDEX.md"):
            incoming = (MARKERS[kind][0] + "\n").encode() + incoming + (MARKERS[kind][1] + "\n").encode()
        mine = read(root, target)
        if mine and managed(mine, kind) is not None and target not in previous.get("files", {}):
            add(None, target, incoming, "mixed", decision="conflict", reason="unowned-managed-block", release=rel)
        else:
            add(None, target, splice(mine, incoming, kind), "mixed", decision="merge" if mine and managed(mine, kind) is None else None,
                release=rel, reason="managed-block-preserves-outside-content")
    if ".agents/PROJECT.md" not in mapped:
        add(None, ".agents/PROJECT.md", read(source, ".agents/PROJECT.template.md"), "project-owned", decision="preserve" if read(root, ".agents/PROJECT.md") else "manual", reason="profile-reconciliation-required", release=".agents/PROJECT.template.md")
    # Existing target policy always wins; proposed permission or hook activation needs review.
    for target, rel in ((".codex/config.toml", ".codex/config.template.toml"), (".codex/hooks.json", ".codex/hooks.json")):
        mine = read(root, target)
        if target.endswith("toml") and mine:
            tomllib.loads(mine.decode())
        elif mine:
            json.loads(mine)
        proposed_config = render_config(root, read(source, rel), effective_permissions) if target.endswith("toml") else read(source, rel)
        if target.endswith("toml") and mine and "permissions" in options:
            wrapped = (MARKERS["toml"][0] + "\n").encode() + proposed_config + (MARKERS["toml"][1] + "\n").encode()
            old = previous.get("files", {}).get(target)
            base = load_blob(root, old) if old else None
            local = managed(mine, "toml")
            combined = merged(base, local, wrapped) if base and local else None
            proposal = splice(mine, combined, "toml") if combined else mine
            try:
                tomllib.loads(proposal.decode())
            except ValueError:
                combined = None
            add(None, target, proposal, "mixed", decision="manual" if combined else "conflict",
                reason="explicit-permission-choice" if combined else "existing-policy-needs-reconciliation",
                release=rel, dependencies=(".codex/gitconfig",), policy={"proposed_config": proposed_config.decode()}, upstream=wrapped)
            continue
        add(None, target, mine if mine is not None else proposed_config, "mixed", decision="preserve" if mine else "manual", reason="preserve-target-policy" if mine else "explicit-policy-review-required", release=rel, dependencies=REQUIRED if target.endswith("json") else (".codex/gitconfig",))
    git_config = ".codex/gitconfig"
    existing_git_config = read(root, git_config)
    add(None, git_config, existing_git_config if existing_git_config is not None else read(source, git_config),
        "project-owned", decision="preserve" if existing_git_config is not None else None,
        reason="preserve-project-git-settings" if existing_git_config is not None else "sandbox-git-defaults", release=git_config)
    settings_actions(root, source_paths, add)
    for rel in target_paths:
        if rel == "AGENTS.override.md":
            continue  # Observed for drift/shadowing; never a migration write target.
        if rel not in proposed:
            add(None, rel, read(root, rel), "project-owned", decision="preserve", reason="unrelated-existing-target")
    # A retained review can acknowledge an exclusion, or reconcile a still-identical
    # manual proposal through the same BASE merge as automatic mappings.
    reviews = previous.get("migration", {}).get("reviews", {})
    for entry, output, upstream, base in contents:
        receipt = reviews.get(review_key(entry, release_digest))
        if entry["decision"] in {"manual", "unsupported", "conflict"} and receipt:
            target = entry["target"]
            if receipt == "keep-target":
                entry["decision"], entry["reason"] = "preserve", "reviewed-preservation"
                output = read(root, target) if target else None
            elif receipt == "accept-proposed" and entry["decision"] == "manual" and output is not None:
                old = previous.get("files", {}).get(target, {})
                old_base = load_blob(root, old)
                mine = read(root, target)
                output = merged(old_base, mine, upstream) if old_base is not None and mine is not None else None
                entry["decision"] = "conflict" if output is None else "preserve" if output == mine else "merge"
                entry["reason"] = "reviewed-proposal-merge" if output is not None else "reviewed-proposal-base-conflict"
            elif receipt == "manual-conversion" and target:
                old_base = load_blob(root, previous.get("files", {}).get(target, {}))
                mine = read(root, target)
                if old_base is not None and mine is not None:
                    output, upstream = mine, old_base
                    entry["decision"], entry["reason"] = "preserve", "reviewed-manual-conversion"
            entry["output_hash"] = None if output is None else digest(output)
        if material is not None:
            material[digest(canonical(entry))] = {"output": output, "upstream": upstream, "source_base": base}
    actions.sort(key=lambda a: (a["target"] or "", a["source"] or "", a["reason"], canonical(a["policy"])) )
    inventory = {"claude": {p: snapshot(root, p) for p in source_paths}, "codex": {p: snapshot(root, p) for p in target_paths}}
    modes = ["already-partial" if target_paths else "fresh"]
    source_known = source_known and verified_count > 0
    if not source_known:
        modes.append("source-kit-version-unknown")
    changed_owned = any(snapshot(root, p).get("hash") != entry.get("installed_hash")
                        or snapshot(root, p).get("mode") != entry.get("installed_mode")
                        for p, entry in previous.get("files", {}).items())
    if changed_owned or any(a["reason"] in {"local-target-changes", "unowned-target-collision", "existing-project-facts-differ", "overlapping-target-changes"} for a in actions):
        modes.append("target-local-changes")
    result = {"schema_version": 1, "kind": "migration-plan", "project": str(root), "from": "claude", "to": "codex",
              "kit_source": str(source), "kit_version": version.group(1).decode(), "kit_digest": release_digest,
              "transform_version": TRANSFORM, "modes": sorted(modes), "inventory": inventory,
              "release_inventory": release_snapshots, "source_baselines": baseline_snapshots,
              "state_inventory": state_snapshots,
              "actions": actions, "dependency_closure": sorted(p for p in proposed if p),
              "mutation_available": True}
    if options:
        result["options"] = options
    result["fingerprint"] = digest(canonical(result))
    return result


def settings_actions(root, source_paths, add):
    """Policy selectors and ordinal addresses only; no config keys/values echoed."""
    for path in (".claude/settings.json", ".claude/settings.local.json"):
        if path not in source_paths:
            continue
        settings = json.loads(read(root, path))
        if not isinstance(settings, dict):
            raise ValueError("settings must be an object")
        permissions = settings.get("permissions", {})
        if not isinstance(permissions, dict):
            raise ValueError("permissions must be an object")
        for tier in ("allow", "ask", "deny"):
            rows = permissions.get(tier, [])
            if not isinstance(rows, list):
                raise ValueError("permission tier must be an array")
            for index, value in enumerate(rows):
                known_skill = isinstance(value, str) and re.fullmatch(r"Skill\([a-z][a-z0-9-]*\)", value)
                wildcard = isinstance(value, str) and ("*" in value or ":" in value)
                reason = "skill-invocation-policy-review" if known_skill else "permission-scope-review"
                if tier in {"allow", "ask"} and wildcard:
                    reason = "dangerous-widened-grant"
                mapping = "manual-command-or-filesystem-policy"
                if known_skill:
                    mapping = "agents/openai.yaml:policy.allow_implicit_invocation"
                elif isinstance(value, str) and value.startswith(("Read(", "Edit(", "Write(")):
                    mapping = "config.toml:permissions.filesystem"
                elif isinstance(value, str) and value.startswith("Bash("):
                    mapping = "command-rules-and-guard; no-prefix-allow-conversion"
                add(path, None, ownership="mixed", decision="unsupported" if wildcard else "manual", reason=reason,
                    policy={"selector": "permissions." + tier, "index": index, "mapping": mapping, "automatic_grant": False})
        hooks = settings.get("hooks", {})
        if not isinstance(hooks, dict):
            raise ValueError("hooks must be an object")
        for index, entries in enumerate(hooks.values()):
            add(path, None, ownership="mixed", decision="manual", reason="hook-registration-review",
                policy={"selector": "hooks", "index": index, "mapping": "review-ported-definitions", "automatic_trust": False})
        remaining = len(set(settings) - {"$schema", "permissions", "hooks"}) + len(set(permissions) - {"allow", "ask", "deny"})
        if remaining:
            add(path, None, ownership="mixed", decision="unsupported", reason="excluded-settings-fields",
                policy={"selector": "unmapped", "count": remaining, "mapping": "exclude-machine-local-and-unknown-fields"})
