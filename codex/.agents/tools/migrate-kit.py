#!/usr/bin/env python3
"""Preview project-local Claude → Codex migration (Python 3.11+).

JSON stdout; --plan/--report create exclusive files outside project and release.
Planning never executes hooks or changes project files. Mutation is unavailable.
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

from kit_lifecycle.engine import payload
from kit_lifecycle.migration import inventory_plan, output_path
from kit_lifecycle.safety import LifecycleError, canonical, relative, root_path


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
    created = []
    try:
        args = parser.parse_args(argv)
        if args.apply or args.resume is not None or args.rollback is not None:
            raise LifecycleError("apply/resume/rollback are unavailable")
        if (args.source_provider, args.target_provider) != ("claude", "codex"):
            raise LifecycleError("only claude to codex is supported")
        root = root_path(args.project)
        for part in args.project.parts[1:]:
            relative(part)
        if ".." in args.project.parts:
            raise LifecycleError("project traversal is forbidden")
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
        paths = [output_path(p, root, release_root, source) for p in (args.plan, args.report) if p]
        if len(paths) != len(set(paths)):
            raise LifecycleError("report and plan require distinct paths")
        # Reserve all outputs before writing, without overwriting an unrelated file.
        for path in paths:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
            created.append((path, fd))
        plan = inventory_plan(root, source)
        review = any(a["decision"] in {"manual", "unsupported", "conflict"} for a in plan["actions"])
        code = 3 if review else 0
        report = {"schema_version": 1, "kind": "migration-report", "status": "review-required" if review else "planned",
                  "exit_code": code, "migration_complete": False,
                  "activation": "unverified; review project trust, overrides, hooks and effective permissions",
                  "plan": plan}
        documents = {args.plan: plan, args.report: report}
        for path, fd in created:
            with os.fdopen(fd, "wb") as stream:
                stream.write(canonical(documents[path]))
        created.clear()
        sys.stdout.buffer.write(canonical(report))
        return code
    except LifecycleError:
        error, code = "invalid or unsafe input; verify absolute roots, release, modes and output paths", 2
    except FileExistsError:
        error, code = "output already exists; choose a new explicit path", 2
    except OSError:
        error, code = "I/O failure; project unchanged", 4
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
    print(json.dumps({"schema_version": 1, "kind": "migration-error", "exit_code": code,
                      "migration_complete": False, "error": error}, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
