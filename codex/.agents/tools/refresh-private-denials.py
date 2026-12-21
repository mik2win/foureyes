"""Refresh an already approved exact-path sandbox inventory without opening private files."""

import argparse
import fnmatch
import json
import os
from pathlib import Path
import re
import tempfile


START = "# private-path-inventory:begin"
END = "# private-path-inventory:end"
SECTION = '[permissions.foureyes-workspace.filesystem.":workspace_roots"]'
# Preserve the installed monolith policy families; this tool never converts glob mode.
PATTERNS = (
    "**/*.db", "*/**/.env", "**/.env.*", "**/secrets", "**/secrets/**",
    "**/.secrets", "**/.secrets/**", "**/credentials", "**/credentials/**",
    "**/credentials*.json", "**/credentials*.yml", "**/credentials*.yaml",
    "**/credentials*.toml", "**/credentials*.ini", "**/credentials*.xml",
    "**/credentials*.csv", "**/credentials*.txt", "**/credentials*.enc",
    "**/credentials*/**",
    "**/.ssh", "**/.ssh/**", "**/.aws", "**/.aws/**", "**/*.pem",
    "**/*.key", "**/*.p12", "**/*.pfx", "**/id_rsa", "**/id_ed25519",
)
RULE = re.compile(r'^\s*("(?:[^"\\]|\\.)*")\s*=\s*"(read|write|deny)"\s*(?:#.*)?$')


def pattern_variants(pattern):
    if "**/" not in pattern:
        return {pattern}
    prefix, tail = pattern.split("**/", 1)
    return {prefix + middle + suffix for middle in ("", "**/")
            for suffix in pattern_variants(tail)}


def inventory(root, explicit_reads):
    patterns = {variant for pattern in PATTERNS for variant in pattern_variants(pattern)}
    found = set()

    def private(relative):
        return relative not in explicit_reads and any(fnmatch.fnmatchcase(relative, p) for p in patterns)

    def failed(error):
        raise error

    for folder, directories, files in os.walk(root, followlinks=False, onerror=failed):
        base = Path(folder)
        retained = []
        for name in directories:
            relative = (base / name).relative_to(root).as_posix()
            if private(relative):
                found.add(relative)
            elif not (base / name).is_symlink():
                retained.append(name)
        directories[:] = retained
        for name in files:
            relative = (base / name).relative_to(root).as_posix()
            if private(relative):
                found.add(relative)
    return found


def refreshed(root, original):
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("An operator-approved exact inventory block is required; glob mode is unchanged")
    before, remainder = original.split(START, 1)
    previous, after = remainder.split(END, 1)
    section = original.split(SECTION + "\n", 1)[1].split("\n[", 1)[0]
    if START not in section or END not in section:
        raise ValueError("Inventory must be inside the workspace filesystem section")
    rules = {json.loads(match[1]): match[2] for line in section.splitlines()
             if (match := RULE.fullmatch(line))}
    if any(access == "deny" and any(c in name for c in "*?[") for name, access in rules.items()):
        raise ValueError("Wildcard denials remain; this helper cannot convert permission modes")
    existing = set()
    for line in previous.splitlines():
        if not line.strip():
            continue
        match = RULE.fullmatch(line)
        if not match or match[2] != "deny":
            raise ValueError("Inventory block must contain exact deny rules only")
        existing.add(json.loads(match[1]))
    reads = {name for name, access in rules.items() if access == "read"}
    paths = existing | inventory(root, reads)
    if any(any(c in name for c in "*?[") for name in paths):
        raise ValueError("A private path contains glob metacharacters; review policy manually")
    # Retain absent paths so recreating a known private file stays denied.
    block = START + "\n" + "\n".join(json.dumps(name) + ' = "deny"' for name in sorted(paths)) + "\n" + END
    return before + block + after, len(paths), len(paths - existing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Update policy; native protected-file approval may be required")
    parser.add_argument("--check", action="store_true", help="Exit 1 if the exact inventory needs refreshing (default)")
    options = parser.parse_args()
    if options.apply and options.check:
        parser.error("choose --apply or --check")
    root = Path(__file__).resolve().parents[2]
    path = root / ".codex/config.toml"
    if any(parent.is_symlink() for parent in [path, *path.parents]):
        raise ValueError("Symlinked policy path is not supported")
    original = path.read_text()
    candidate, total, added = refreshed(root, original)
    if candidate == original:
        print("Private-path inventory current (%d exact denials); no private contents opened" % total)
        return 0
    if not options.apply:
        print("Private-path inventory needs refresh (%d new paths); run with --apply, then restart Codex" % added)
        return 1
    descriptor, name = tempfile.mkstemp(prefix=".private-path-inventory-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "w") as stream:
            stream.write(candidate)
        os.chmod(temporary, path.stat().st_mode)
        if path.read_text() != original:
            raise ValueError("Policy changed during inventory; rerun against the current file")
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()
    print("Private-path inventory refreshed (%d exact denials); restart Codex" % total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
