#!/usr/bin/env python3
"""Plan, apply and recover project-local Claude → Codex migration (Python 3.11+).

JSON stdout; --plan/--report create exclusive files outside project and release.
Planning never executes hooks or changes project files. Apply requires a current plan.
"""
import sys
sys.dont_write_bytecode = True

import argparse
import json
import os
from pathlib import Path

if sys.version_info < (3, 11):
    print('{"kind":"migration-error","schema_version":1,"exit_code":2,"migration_complete":false,"error":"Python 3.11+ required"}')
    sys.exit(2)

from kit_lifecycle import engine
from kit_lifecycle.engine import payload
from kit_lifecycle.migration import inventory_plan, output_path
from kit_lifecycle.migration_apply import ReviewRequired, materialize, validate_transaction
from kit_lifecycle.safety import InterruptedTransaction, LifecycleError, canonical, read, relative, root_path


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise LifecycleError("invalid CLI arguments; use --help")


def main(argv=None):
    parser = Parser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--from", dest="source_provider", default="claude")
    parser.add_argument("--to", dest="target_provider", default="codex")
    parser.add_argument("--kit-source", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--dry-run", action="store_true")
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--resume")
    modes.add_argument("--rollback")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--resolutions", type=Path, help="outside-input addressed JSON review; bound to the plan fingerprint")
    parser.add_argument("--options", type=Path, help="outside-input reviewed project permission choices for preview")
    created = []
    transaction = None
    started = False
    try:
        args = parser.parse_args(argv)
        if (args.source_provider, args.target_provider) != ("claude", "codex"):
            raise LifecycleError("only claude to codex is supported")
        root = root_path(args.project)
        for part in args.project.parts[1:]:
            relative(part)
        if ".." in args.project.parts:
            raise LifecycleError("project traversal is forbidden")
        recovery = args.resume is not None or args.rollback is not None
        if recovery:
            if args.plan or args.resolutions or args.kit_source or args.options:
                raise LifecycleError("recovery uses only its retained journal")
            identifier = args.resume or args.rollback
            engine.transaction_path(identifier)
            transaction = identifier
            journal = validate_transaction(root, transaction)
            origin = journal
            if journal["plan"]["operation"] == "rollback":
                origin = validate_transaction(root, journal["plan"]["rollback_id"], allow_rollback=False)
            source = release_root = Path(origin["plan"]["source"])
        else:
            if args.apply and not args.plan:
                raise LifecycleError("apply requires a concrete plan")
            if args.resolutions and not args.apply:
                raise LifecycleError("resolutions require apply")
            if args.options and args.apply:
                raise LifecycleError("apply uses the permission choices bound into the reviewed plan")
            declared = args.kit_source or Path(__file__).resolve().parents[1]
            if not declared.is_absolute() or ".." in declared.parts:
                raise LifecycleError("kit source must be absolute without traversal")
            release_root = root_path(declared)
            for part in declared.parts[1:]:
                relative(part)
            source = payload(release_root)
        if any(a == b or a.is_relative_to(b) or b.is_relative_to(a)
               for a, b in [(root, release_root)]):
            raise LifecycleError("project and release must be disjoint")
        inputs = [p for p in (args.plan if args.apply else None, args.resolutions, args.options) if p]
        documents = {}
        for path in inputs:
            output_path(path, root, release_root, source, existing=True)
            documents[path] = json.loads(read(path.parent, path.name))
        paths = [output_path(p, root, release_root, source) for p in
                 (None if args.apply else args.plan, args.report) if p]
        if len(paths) != len(set(paths)):
            raise LifecycleError("report and plan require distinct paths")
        if set(paths) & set(inputs) or len(inputs) != len(set(inputs)):
            raise LifecycleError("inputs and outputs require distinct paths")
        # Reserve all outputs before writing, without overwriting an unrelated file.
        for path in paths:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
            created.append((path, fd))
        activation = "unverified; review profile, project trust, overrides, hooks and effective permissions in a new session"
        if recovery or args.apply:
            outcomes = []
            if args.apply:
                plan, outcomes = materialize(root, source, documents[args.plan], documents.get(args.resolutions))
                started = True
                result = engine.apply(root, plan)
            elif args.resume:
                plan = journal["plan"]
                started = True
                result = engine.resume(root, args.resume)
                if plan["operation"] == "rollback":
                    result["status"] = "rolled-back"
            else:
                plan = engine.rollback_plan(root, args.rollback)
                if plan["conflicts"]:
                    raise ReviewRequired("rollback conflicts; later user changes preserved")
                if journal["status"] == "ROLLED_BACK":
                    result = {"status": "unchanged", "transaction": args.rollback, "changed": 0}
                else:
                    started = True
                    result = engine.apply(root, plan)
                if result["status"] != "unchanged":
                    result["status"] = "rolled-back"
            transaction = result.get("transaction")
            if args.resume or result["status"] == "unchanged":
                state = engine.load_manifest(root)
                outcomes = sorted(state.get("migration", {}).get("preserved", {}).values(), key=lambda row: canonical(row))
            code = 0
            report = {"schema_version": 1, "kind": "migration-result", "status": result["status"],
                      "exit_code": code, "migration_complete": False, "activation": activation,
                      "transaction": transaction, "changed": result.get("changed", 0),
                      "paths": [a["target"] for a in plan["actions"] if a["target"] != engine.MANIFEST],
                      "manual": outcomes, "recovery_boundary": ".agents/.kit-backups/<transaction>/journal.json"}
        else:
            plan = inventory_plan(root, source, options=documents.get(args.options, {}))
            review = any(a["decision"] in {"manual", "unsupported", "conflict"} for a in plan["actions"])
            code = 3 if review else 0
            report = {"schema_version": 1, "kind": "migration-report", "status": "review-required" if review else "planned",
                      "exit_code": code, "migration_complete": False, "activation": activation, "plan": plan}
            documents[args.plan] = plan
        documents[args.report] = report
        for path, fd in created:
            with os.fdopen(fd, "wb") as stream:
                stream.write(canonical(documents[path]))
        created.clear()
        sys.stdout.buffer.write(canonical(report))
        return code
    except InterruptedTransaction as exc:
        transaction = exc.transaction
        error, code = "transaction interrupted; use retained journal to resume or rollback", 4
    except ReviewRequired:
        error, code = "stale plan, unresolved review or recovery conflict; preview and reconcile", 3
    except LifecycleError:
        if started and recovery:
            error, code = "recovery conflict; preserve later changes and reconcile the journal", 3
        else:
            error, code = "invalid or unsafe input; verify absolute roots, release, modes and output paths", 2
    except FileExistsError:
        error, code = "output already exists; choose a new explicit path", 2
    except OSError:
        error, code = "I/O failure; inspect transaction recovery boundary" if started else "I/O failure; project unchanged", 4
    except (ValueError, TypeError, KeyError, UnicodeError):
        error, code = "malformed project or release metadata; manual review required", 3
    finally:
        for path, fd in created:
            try:
                os.close(fd)
            except OSError:
                pass
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass
    print(error, file=sys.stderr)
    result = {"schema_version": 1, "kind": "migration-error", "exit_code": code,
              "migration_complete": False, "error": error}
    if transaction is not None:
        result.update(transaction=transaction, recovery_boundary=".agents/.kit-backups/<transaction>/journal.json")
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
