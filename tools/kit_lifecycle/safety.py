"""Bounded path access and byte-preserving state storage; no shell execution."""
from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tempfile


class LifecycleError(ValueError):
    pass


class InterruptedTransaction(LifecycleError):
    def __init__(self, identifier):
        self.transaction = identifier
        super().__init__(f"transaction {identifier} interrupted; resume or rollback from its journal")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def encode(data: bytes | None) -> str | None:
    return None if data is None else base64.b64encode(data).decode("ascii")


def decode(data: str | None) -> bytes | None:
    return None if data is None else base64.b64decode(data, validate=True)


def safe_name(name: str) -> bool:
    lower = name.lower()
    return not (lower.startswith((".env", "secret", ".secret", "credential", "auth"))
                or lower in {".ssh", ".aws", ".git", "sessions", "transcripts", "memory", "agent-memory"}
                or lower.endswith((".pem", ".key", ".p12", ".pfx", ".keystore"))
                or lower in {"id_rsa", "id_ed25519"})


def relative(value: str) -> str:
    if not isinstance(value, str) or not value or "\\" in value:
        raise LifecycleError("invalid relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(p in {"..", "."} or not safe_name(p) for p in value.split("/")):
        raise LifecycleError(f"unsafe path: {value}")
    return path.as_posix()


def root_path(value: str | Path) -> Path:
    path = Path(value)
    if not path.is_absolute() or not path.is_dir():
        raise LifecycleError("project/source must be an existing absolute directory")
    for parent in (path, *path.parents):
        if parent.is_symlink():
            raise LifecycleError("symlinked project/source root")
    return path.resolve()


def checked(root: Path, rel: str) -> Path:
    rel = relative(rel)
    path = root / rel
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink():
            raise LifecycleError(f"symlink target: {rel}")
    return path


def read(root: Path, rel: str) -> bytes | None:
    path = checked(root, rel)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise LifecycleError(f"not an independent regular file: {rel}")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            return stream.read()
    finally:
        os.close(fd)


def mode(root: Path, rel: str) -> int | None:
    path = checked(root, rel)
    if not path.exists():
        return None
    return stat.S_IMODE(path.stat().st_mode)


def snapshot(root: Path, rel: str) -> dict:
    data = read(root, rel)
    return {"hash": None if data is None else digest(data), "mode": mode(root, rel)}


def write(root: Path, rel: str, data: bytes | None, permissions: int = 0o644) -> None:
    path = checked(root, rel)
    if path.exists():
        read(root, rel)  # Refuse links, devices and directories even on deletion.
    if data is None:
        if path.exists():
            path.unlink()
            sync_directory(path.parent)
        return
    created = []
    directory = path.parent
    while not directory.exists():
        created.append(directory)
        directory = directory.parent
    path.parent.mkdir(parents=True, exist_ok=True)
    for directory in reversed(created):
        sync_directory(directory.parent)
    checked(root, rel)
    fd, tmp = tempfile.mkstemp(prefix=".kit-write-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fchmod(stream.fileno(), permissions)
            os.fsync(stream.fileno())
        checked(root, rel)
        os.replace(tmp, path)
        sync_directory(path.parent)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def sync_directory(path: Path) -> None:
    """Persist a replaced/unlinked directory entry along with the file bytes."""
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def installed_path(rel: str) -> str:
    rel = relative(rel)
    if rel in {"AGENTS.md", ".gitignore", ".agents/PROJECT.md", ".agents/.kit-manifest.json",
               ".codex/config.toml", ".codex/gitconfig", ".codex/hooks.json"}:
        return rel
    if any(rel.startswith(prefix) for prefix in (
        ".agents/skills/", ".agents/rules/", ".agents/docs/", ".agents/schemas/", ".agents/tools/",
        ".codex/agents/", ".codex/hooks/", ".codex/rules/")):
        return rel
    raise LifecycleError(f"outside installed ownership boundary: {rel}")


def files(root: Path, start: str, probe: bool = False) -> list[str]:
    start_path = checked(root, start) if start else root
    if not start_path.exists():
        return []
    blocked = {"node_modules", "vendor", ".venv", "venv", "build", "dist", "__pycache__", ".cache", ".kit-base", ".kit-backups", ".kit-incoming", ".bootstrap-backup"}
    if probe:
        blocked |= {".agents", ".codex", ".claude", "_backlog", ".kit-base", ".kit-backups", ".kit-incoming"}
    found = []
    def inaccessible(error):
        raise LifecycleError("unreadable source directory")
    for directory, dirs, names in os.walk(start_path, followlinks=False, onerror=inaccessible):
        base = Path(directory)
        dirs[:] = sorted(d for d in dirs if safe_name(d) and d not in blocked
                         and not (base / d).is_symlink())
        for name in sorted(names):
            path = base / name
            if safe_name(name) and name not in blocked and not path.is_symlink() and path.is_file():
                found.append(path.relative_to(root).as_posix())
    return found


def blob(root: Path, data: bytes) -> str:
    rel = f".agents/.kit-base/{digest(data)}"
    existing = read(root, rel)
    if existing is not None and existing != data:
        raise LifecycleError("corrupt BASE store")
    if existing is None:
        write(root, rel, data)
    return rel


def load_blob(root: Path, entry: dict, prefix: str = "base") -> bytes | None:
    sha, rel = entry.get(prefix + "_hash"), entry.get(prefix + "_blob")
    if not isinstance(sha, str) or rel != f".agents/.kit-base/{sha}" or len(sha) != 64:
        return None
    data = read(root, rel)
    return data if data is not None and digest(data) == sha else None
