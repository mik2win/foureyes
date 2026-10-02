#!/usr/bin/env python3
"""Install/update/remove a project-local Codex release with reviewed plans and real BASE bytes.

Python 3.11+ stdlib. Dry-run is the default. Plan files and options live outside the project.
No Git mutations, home configuration, trust changes, project commands or executable probes.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from kit_lifecycle.engine import (MANIFEST, apply, clean, cleanup_plan, payload, plan_install,
                                  plan_teardown, rollback_plan, resume, transaction_path)
from kit_lifecycle.safety import LifecycleError, canonical, read, root_path, write


def external(path: Path, root: Path) -> Path:
    path = path.absolute()
    if path.is_relative_to(root):
        raise LifecycleError("options/plan must be outside the target project")
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise LifecycleError("symlinked options/plan")
    # Apply the same private-path exclusions before opening an external file.
    from kit_lifecycle.safety import relative
    for part in path.parts[1:]:
        relative(part)
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["bootstrap", "update", "teardown", "rollback", "cleanup", "resume"])
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--kit-source", type=Path)
    parser.add_argument("--options", type=Path, help="reviewed JSON project facts, pack decisions and scopes")
    parser.add_argument("--transaction", help="transaction id for rollback/cleanup/resume")
    parser.add_argument("--plan", type=Path, help="outside-project preview file; required by --apply")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    try:
        root = root_path(args.project)
        if args.operation == "resume":
            if not args.apply or not args.transaction:
                raise LifecycleError("resume requires --apply and --transaction (uses the retained reviewed journal)")
            result = resume(root, args.transaction)
            print(json.dumps(result, indent=2))
            return 0
        options = {}
        if args.options:
            path = external(args.options, root)
            options = json.loads(read(path.parent, path.name))
        if args.operation in {"bootstrap", "update"}:
            if args.kit_source is None:
                raise LifecycleError("explicit --kit-source required; installed helpers do not depend on a checkout")
            source = payload(args.kit_source)
            if source == root or source.is_relative_to(root) or root.is_relative_to(source):
                raise LifecycleError("source and target must be disjoint trees")
            plan = plan_install(root, source, args.operation, options)
        elif args.operation == "teardown":
            plan = plan_teardown(root)
        else:
            if not args.transaction:
                raise LifecycleError("rollback/cleanup requires --transaction")
            plan = rollback_plan(root, args.transaction) if args.operation == "rollback" else cleanup_plan(root, args.transaction)
        if args.apply:
            if not args.plan:
                raise LifecycleError("--apply requires the concrete reviewed --plan")
            path = external(args.plan, root)
            reviewed = json.loads(read(path.parent, path.name))
            if reviewed != plan:
                raise LifecycleError("stale or altered plan; preview again after reviewing changed inputs")
            result = clean(root, plan) if args.operation == "cleanup" else apply(root, plan)
            if args.operation == "rollback" and result.get("transaction"):
                folder = transaction_path(args.transaction)
                journal = json.loads(read(root, folder + "/journal.json"))
                journal["status"] = "ROLLED_BACK"
                write(root, folder + "/journal.json", canonical(journal))
            print(json.dumps(result, indent=2))
        else:
            if args.plan:
                path = external(args.plan, root)
                write(path.parent, path.name, canonical(plan))
            summary = {k: v for k, v in plan.items() if k not in {"actions", "bases", "staged", "options"}}
            summary["actions"] = [{k: v for k, v in a.items() if k != "after"} for a in plan["actions"]]
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 2 if plan.get("conflicts") else 0
    except (LifecycleError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"kit-lifecycle: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
