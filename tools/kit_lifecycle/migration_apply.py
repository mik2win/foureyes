"""Reviewed migration materialization using the shared ownership transaction engine."""
from __future__ import annotations

import copy
import json
import re
import tomllib
from pathlib import Path

from . import engine
from .migration import inventory_plan, review_key
from .safety import (LifecycleError, canonical, checked, decode, digest, encode, installed_path,
                     mode, read, relative, snapshot)


class ReviewRequired(LifecycleError):
    pass


def resolutions_for(plan, document):
    if document is None:
        return {}
    if (not isinstance(document, dict) or set(document) != {"schema_version", "plan_fingerprint", "actions"}
            or document["schema_version"] != 1 or document["plan_fingerprint"] != plan["fingerprint"]
            or not isinstance(document["actions"], dict)):
        raise ReviewRequired("stale or invalid addressed resolutions")
    known = {digest(canonical(a)): a for a in plan["actions"]}
    for key, item in document["actions"].items():
        if key not in known or not isinstance(item, dict):
            raise ReviewRequired("resolution does not address a current action")
        action = item.get("action")
        allowed = {"action", "evidence", "content"} if action == "merge" else {"action", "evidence"}
        if (set(item) != allowed or action not in {"keep-target", "accept-proposed", "merge"}
                or not isinstance(item.get("evidence"), str) or not item["evidence"].strip()):
            raise ReviewRequired("resolution needs an exact action and review evidence")
        a = known[key]
        if a["decision"] not in {"manual", "unsupported", "conflict"}:
            raise ReviewRequired("resolution addresses an already resolved action")
        if a["reason"] in {"missing-referenced-helper", "multiple-source-destination", "symlink-runtime-artifact"}:
            raise ReviewRequired("unsafe or incomplete inputs must be corrected before preview")
        if action == "accept-proposed" and (a["output_hash"] is None or a["decision"] != "manual"):
            raise ReviewRequired("no safe concrete proposal to accept")
        if action == "merge" and (not a["target"] or a["decision"] == "unsupported"
                                  or not isinstance(item.get("content"), str)):
            raise ReviewRequired("manual conversion needs an addressed target and exact text")
        if a["decision"] == "unsupported" and action != "keep-target":
            raise ReviewRequired("unsupported behavior cannot become an automatic grant")
    return document["actions"]


def materialize(root, source, reviewed, resolutions=None):
    for state_path in (".agents/.kit-backups", ".agents/.kit-incoming", ".agents/.kit-base"):
        folder = checked(root, state_path)
        if folder.exists() and not folder.is_dir():
            raise LifecycleError("state storage must be a real directory")
    transactions = checked(root, ".agents/.kit-backups")
    if transactions.exists():
        for folder in sorted(transactions.iterdir()):
            if not re.fullmatch(r"[a-f0-9]{32}", folder.name):
                continue
            data = read(root, engine.transaction_path(folder.name) + "/journal.json")
            if data is not None and json.loads(data).get("status") == "PREPARED":
                raise ReviewRequired("recover the pending transaction before starting another apply")
    material = {}
    current = inventory_plan(root, source, material, reviewed.get("options", {}))
    if current != reviewed:
        raise ReviewRequired("stale or altered plan; preview changed inputs again")
    choices = resolutions_for(current, resolutions)
    previous = engine.load_manifest(root)
    manifest = copy.deepcopy(previous)
    manifest.update(schema_version=2, provider="codex", kit_version=current["kit_version"],
                    kit_digest=current["kit_digest"], transform_version=current["transform_version"],
                    activation="UNVERIFIED; review profile, overrides, project trust, hook definitions and effective permissions")
    manifest.setdefault("options", {})
    if current.get("options", {}).get("permissions") is not None:
        manifest["options"]["permissions"] = current["options"]["permissions"]
    migration = manifest.setdefault("migration", {"from": "claude", "transform_version": current["transform_version"], "reviews": {}})
    preserved = migration.setdefault("preserved", {})
    actions, bases, conflicts = [], {}, []

    def store(data):
        if data is None:
            return None, None
        sha = digest(data)
        bases[sha] = encode(data)
        return sha, f".agents/.kit-base/{sha}"

    for a in current["actions"]:
        key = digest(canonical(a))
        target = a["target"]
        if target == engine.MANIFEST:
            continue
        item = material[key]
        output, upstream = item["output"], item["upstream"]
        choice = choices.get(key)
        unresolved = a["decision"] in {"manual", "unsupported", "conflict"}
        if unresolved and choice is None:
            conflicts.append({"target": target, "source": a["source"], "reason": a["reason"]})
            continue
        if choice:
            if choice["action"] == "keep-target":
                if target == ".codex/config.toml" and current.get("options", {}).get("permissions") is not None:
                    raise ReviewRequired("to retain existing permissions, preview again without a replacement choice")
                output = read(root, target) if target else None
                # Preservation does not take ownership of an unfamiliar artifact.
                migration["reviews"][review_key(a, current["kit_digest"])] = "keep-target"
                preserved[review_key(a, current["kit_digest"])] = {"target": target, "source": a["source"],
                                                                "status": "manual-preserved", "reason": a["reason"]}
                continue
            if choice["action"] == "merge":
                output = choice["content"].encode()
                # A reviewed conversion is a transformed source, never a fabricated legacy BASE.
                upstream = output if upstream is None else upstream
                migration["reviews"][review_key(a, current["kit_digest"])] = "manual-conversion"
            else:
                migration["reviews"][review_key(a, current["kit_digest"])] = "accept-proposed"
        if not target:
            continue
        installed_path(target)
        mine = read(root, target)
        old = previous["files"].get(target)
        if a["reason"] in {"reviewed-preservation", "preserve-target-policy", "unrelated-existing-target"}:
            continue
        if a["ownership"] == "intentionally-excluded":
            if target not in manifest["excluded"]:
                manifest["excluded"].append(target)
            continue
        if output is None or (a["source"] is None and a["decision"] == "preserve" and old is None):
            # Existing config, project skills and unrelated files remain unowned.
            continue
        if not isinstance(output, bytes) or upstream is None:
            raise ReviewRequired("missing concrete output or transformed source")
        kind = None
        if target in {"AGENTS.md", ".agents/rules/INDEX.md"}:
            kind = "markdown"
            if choice and choice["action"] == "merge":
                local, proposed = engine.managed(mine, kind), engine.managed(output, kind)
                if proposed is None or engine.splice(mine, proposed, kind) != output:
                    raise ReviewRequired("manual mixed merge must preserve all outside prose")
            upstream = engine.managed(upstream, kind)
            if upstream is None:
                raise ReviewRequired("missing managed source block")
        elif target == ".codex/config.toml":
            tomllib.loads(output.decode())
            if current.get("options", {}).get("permissions") is not None:
                engine.permission_choices.check_config(output, current["options"]["permissions"],
                    engine.render_config(root, read(source, ".codex/config.template.toml"), current["options"]["permissions"]))
            if mine is None:
                # A fresh reviewed definition is owned as a bounded block.
                begin, end = engine.MARKERS["toml"]
                output = (begin + "\n").encode() + output + ("\n" + end + "\n").encode()
                upstream = output
                kind = "toml"
            elif engine.managed(output, "toml") is not None:
                if choice and choice["action"] == "merge" and engine.managed(mine, "toml") is not None:
                    if engine.splice(mine, engine.managed(output, "toml"), "toml") != output:
                        raise ReviewRequired("manual config merge must preserve outside settings")
                upstream = engine.managed(upstream, "toml")
                if upstream is None:
                    raise ReviewRequired("missing managed config baseline")
                kind = "toml"
        elif target == ".codex/hooks.json":
            json.loads(output)
            kind = "json"
        permissions = a["output_mode"] if a["output_mode"] is not None else 0o644
        if mine is not None:
            permissions = mode(root, target)
        if not 0 <= permissions <= 0o777:
            raise ReviewRequired("special permission bits require manual reconciliation")
        source_data = read(root, a["source"]) if a["source"] else read(source, a["release"]) if a["release"] else upstream
        raw_release = read(source, a["release"]) if a["release"] else None
        source_hash, source_blob = store(source_data)
        base_hash, base_blob = store(upstream)
        original_hash, original_blob = store(mine) if old is None else (old.get("original_hash"), old.get("original_blob"))
        entry = {"ownership": a["ownership"], "provider": "codex", "kit_version": current["kit_version"],
                 "source_provider": "claude" if a["source"] else "codex",
                 "source_path": a["source"] or a["release"] or target,
                 "source_name": Path(a["source"] or a["release"] or target).parent.name,
                 "pack": old.get("pack") if old else None, "transform_version": current["transform_version"],
                 "source_hash": source_hash, "source_blob": source_blob,
                 "base_hash": base_hash, "base_blob": base_blob, "base_mode": permissions,
                 "installed_hash": digest(output), "installed_mode": permissions,
                 "original_hash": original_hash, "original_blob": original_blob,
                 "original_mode": old.get("original_mode") if old else mode(root, target)}
        if kind:
            entry.update(mixed_kind=kind, managed_sections=sorted(json.loads(upstream)) if kind == "json" else ["feature-flow-kit"])
        if a["source"]:
            release_hash, release_blob = store(raw_release)
            claude_base_hash, claude_base_blob = store(item["source_base"])
            entry["migration"] = {"source_provider": "claude", "source_path": a["source"],
                                  "source_hash": source_hash, "source_blob": source_blob,
                                  "source_base_hash": claude_base_hash, "source_base_blob": claude_base_blob,
                                  "codex_path": a["release"], "codex_hash": release_hash, "codex_blob": release_blob,
                                  "transform_version": current["transform_version"]}
        elif old and old.get("migration"):
            entry["migration"] = old["migration"]
        # Pristine previously installed metadata remains stable on local-only changes.
        if old and output == mine and base_hash == old.get("base_hash") and source_hash == old.get("source_hash"):
            entry = old
        manifest["files"][target] = entry
        if output != mine or permissions != mode(root, target):
            actions.append({"target": target, "before": snapshot(root, target), "after": encode(output),
                            "after_mode": permissions, "verdict": "migration"})
    if conflicts:
        raise ReviewRequired("unresolved actions; review the concrete plan before mutation")
    manifest["excluded"].sort()
    state = canonical(manifest)
    if state != read(root, engine.MANIFEST):
        actions.append({"target": engine.MANIFEST, "before": snapshot(root, engine.MANIFEST),
                        "after": encode(state), "after_mode": mode(root, engine.MANIFEST) or 0o600, "verdict": "state"})
    staged = {rel: {"data": encode(read(source, rel)), "mode": mode(source, rel)} for rel in current["release_inventory"]}
    plan = {"schema_version": 1, "operation": "migrate", "project": str(root), "source": str(source),
            "migration_fingerprint": current["fingerprint"], "actions": actions, "conflicts": [],
            "bases": bases, "staged": staged, "manifest_before": snapshot(root, engine.MANIFEST)}
    plan["plan_hash"] = digest(canonical(plan))
    return plan, sorted(preserved.values(), key=lambda row: canonical(row))


def validate_transaction(root, identifier, allow_rollback=True):
    """Validate recovery scope and every retained pre/post image before engine writes."""
    folder = engine.transaction_path(identifier)
    data = read(root, folder + "/journal.json")
    if data is None:
        raise ReviewRequired("transaction journal unavailable")
    journal = json.loads(data)
    plan = journal["plan"]
    unhashed = {k: v for k, v in plan.items() if k != "plan_hash"}
    if (journal["id"] != identifier or plan["project"] != str(root)
            or plan["operation"] not in {"migrate", "rollback"}
            or journal["status"] not in {"PREPARED", "APPLIED", "ROLLED_BACK"}
            or digest(canonical(unhashed)) != plan["plan_hash"] or plan["conflicts"]):
        raise ReviewRequired("invalid migration journal")
    if plan["operation"] == "rollback":
        if not allow_rollback or plan["rollback_id"] == identifier:
            raise ReviewRequired("invalid rollback lineage")
        original = validate_transaction(root, plan["rollback_id"], allow_rollback=False)
        if original["plan"]["operation"] != "migrate":
            raise ReviewRequired("rollback requires an original migration")
    if len(journal["records"]) != len(plan["actions"]):
        raise ReviewRequired("incomplete recovery ledger")
    targets = set()
    for record, action in zip(journal["records"], plan["actions"]):
        target = installed_path(action["target"])
        if target in targets or action != record["action"] or type(record["done"]) is not bool:
            raise ReviewRequired("invalid recovery action")
        targets.add(target)
        preimage = decode(record["before_data"])
        sha = None if preimage is None else digest(preimage)
        if sha != record["before_hash"] or sha != action["before"]["hash"]:
            raise ReviewRequired("invalid recovery preimage")
        expected = folder + "/files/" + target if preimage is not None else None
        if record["backup"] != expected:
            raise ReviewRequired("invalid backup boundary")
        if expected:
            retained = read(root, expected)
            if retained is not None and (retained != preimage or mode(root, expected) != action["before"]["mode"]):
                raise ReviewRequired("modified backup")
        decode(action["after"])
        for permissions in (action["before"]["mode"], action["after_mode"]):
            if permissions is not None and (type(permissions) is not int or not 0 <= permissions <= 0o777):
                raise ReviewRequired("invalid recovery mode")
    ledger = []
    for rel, item in plan["staged"].items():
        relative(rel)
        destination = f".agents/.kit-incoming/{identifier}/codex/{rel}"
        value = decode(item["data"])
        ledger.append({"path": destination, "hash": digest(value), "mode": item["mode"]})
        retained = read(root, destination)
        if retained is not None and (retained != value or mode(root, destination) != item["mode"]):
            raise ReviewRequired("modified staging")
    if ledger != journal["staged"]:
        raise ReviewRequired("invalid staging ledger")
    for sha, data in plan["bases"].items():
        if not re.fullmatch(r"[a-f0-9]{64}", sha) or digest(decode(data)) != sha:
            raise ReviewRequired("invalid retained BASE")
        retained = read(root, f".agents/.kit-base/{sha}")
        if retained is not None and digest(retained) != sha:
            raise ReviewRequired("corrupt retained BASE")
    return journal
