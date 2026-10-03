"""Validate reviewed project choices and render native policy plus scoped guidance."""
from __future__ import annotations

import json
import re
from pathlib import PurePosixPath

from .safety import LifecycleError, safe_name


def normalize(value: dict) -> dict:
    if not isinstance(value, dict) or set(value) - {"workspace", "filesystem", "network", "notes"}:
        raise LifecycleError("permissions must contain only workspace, filesystem, network and notes")
    workspace = value.get("workspace", "write")
    if not isinstance(workspace, str) or workspace not in {"read", "write"}:
        raise LifecycleError("workspace access must be read or write")
    filesystem = value.get("filesystem", {})
    if not isinstance(filesystem, dict):
        raise LifecycleError("filesystem choices must map project-relative directories/files to access")
    for path, access in filesystem.items():
        if not isinstance(path, str) or not path or not isinstance(access, str) or access not in {"read", "write", "deny"}:
            raise LifecycleError("invalid filesystem choice")
        parts = path.split("/")
        if PurePosixPath(path).is_absolute() or any(p in {"", ".", ".."} for p in parts) or any(c in path for c in "\\*?[]") or any(ord(c) < 32 for c in path):
            raise LifecycleError("filesystem choices require literal project-relative paths")
        protected = any(p in {".git", ".codex", "AGENTS.md", "AGENTS.override.md"} for p in parts) or path == ".agents" or any(
            path == p or path.startswith(p + "/") for p in (".agents/skills", ".agents/rules", ".agents/docs", ".agents/schemas", ".agents/tools"))
        if protected or (access != "deny" and any(not safe_name(p) for p in parts)):
            raise LifecycleError("choices cannot override protected policy or grant private-path access")
    network = value.get("network", {})
    if not isinstance(network, dict) or set(network) - {"mode", "domains", "access", "allow_local_binding"}:
        raise LifecycleError("invalid network choice fields")
    mode = network.get("mode", "off")
    access = network.get("access", "read")
    local = network.get("allow_local_binding", False)
    if not isinstance(mode, str) or mode not in {"off", "allowlist", "unrestricted"} or not isinstance(access, str) or access not in {"read", "write"} or type(local) is not bool:
        raise LifecycleError("invalid network mode, intended access or local binding choice")
    domains = network.get("domains", {})
    if not isinstance(domains, dict):
        raise LifecycleError("domains must map host patterns to allow or deny")
    for host, decision in domains.items():
        if not isinstance(host, str) or not isinstance(decision, str) or decision not in {"allow", "deny"}:
            raise LifecycleError("invalid domain decision")
        bare = host[3:] if host.startswith("**.") else host[2:] if host.startswith("*.") else host
        if host == "*":
            if mode != "unrestricted" or decision != "allow":
                raise LifecycleError("global wildcard requires explicit unrestricted mode")
        elif not re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?", bare) or any(
                not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?", label) for label in bare.split(".")):
            raise LifecycleError("use lowercase host patterns without schemes, ports, paths or credentials")
    if mode == "off" and (domains or local or access != "read"):
        raise LifecycleError("network off cannot include active domain/binding/write choices")
    if mode == "allowlist" and not any(d == "allow" for d in domains.values()):
        raise LifecycleError("allowlist requires at least one explicitly allowed host")
    if mode == "unrestricted":
        domains = {**domains, "*": "allow"}
    notes = value.get("notes", "")
    if not isinstance(notes, str) or len(notes) > 4000 or any(ord(c) < 32 and c not in "\n\t" for c in notes):
        raise LifecycleError("notes must be bounded project guidance without control characters")
    if "<!--" in notes or "-->" in notes:
        raise LifecycleError("notes cannot contain managed-block markers")
    return {"workspace": workspace, "filesystem": dict(sorted(filesystem.items())),
            "network": {"mode": mode, "domains": dict(sorted(domains.items())), "access": access,
                        "allow_local_binding": local}, "notes": notes.strip()}


def render(template: bytes, choice: dict) -> bytes:
    choice = normalize(choice)
    text = template.decode("utf-8")
    header = '[permissions.foureyes-workspace.filesystem.":workspace_roots"]\n'
    start = text.index(header) + len(header)
    # Only the workspace default changes; protected and private-path rules survive.
    tail = text[start:].replace('"." = "write"', '"." = ' + json.dumps(choice["workspace"]), 1)
    entries = ''.join(f'{json.dumps(p)} = {json.dumps(a)}\n' for p, a in choice["filesystem"].items())
    text = text[:start] + entries + tail
    # More-specific workspace grants must also be narrowed by the readonly profile.
    readonly = '[permissions.foureyes-readonly.filesystem.":workspace_roots"]\n'
    narrowed = ''.join(f'{json.dumps(p)} = "read"\n' for p, a in choice["filesystem"].items() if a == "write")
    text = text.replace(readonly, readonly + narrowed, 1)
    network = choice["network"]
    if network["mode"] != "off":
        header = '[permissions.foureyes-workspace.network]\nenabled = false'
        text = text.replace(header, header.replace('false', 'true'), 1)
        text += '\n[features]\nnetwork_proxy = true\n'
        text += '\n[permissions.foureyes-workspace.network.domains]\n'
        text += ''.join(f'{json.dumps(h)} = {json.dumps(d)}\n' for h, d in network["domains"].items())
        if network["allow_local_binding"]:
            text = text.replace('[permissions.foureyes-workspace.network]\nenabled = true',
                                '[permissions.foureyes-workspace.network]\nenabled = true\nallow_local_binding = true', 1)
    return text.encode("utf-8")


def guidance(snippet: bytes, choice: dict) -> bytes:
    choice = normalize(choice)
    network = choice["network"]
    text = '\n## Reviewed project access choices\n\n'
    text += f'Workspace default: {choice["workspace"]}. Additional path rules are in the effective permission profile. Command network mode: {network["mode"]}.\n\n'
    if network["mode"] != "off":
        text += f'Remote operation intent: {network["access"]}. Domain filtering grants destination access, not read-only API enforcement. '
        text += ('Do not perform remote mutations; actual read-only access requires service-side permissions or an enforcing gateway.\n\n' if network["access"] == "read" else 'Remote mutations still require task-specific authorization and service-side permissions; this choice does not authorize Git publication, deploy or other operator actions.\n\n')
    if choice["notes"]:
        text += 'Additional project guidance, subject to higher-priority instructions: ' + ' '.join(choice["notes"].splitlines()) + '\n\n'
    marker = b'<!-- feature-flow-kit:end -->'
    if snippet.count(marker) != 1:
        raise LifecycleError("guidance template needs a unique managed end marker")
    return snippet.replace(marker, text.encode("utf-8") + marker, 1)


def check_config(config: bytes, choice: dict, baseline: bytes | None = None) -> None:
    """A manual migration reconciliation must implement the choices it records."""
    import tomllib
    choice = normalize(choice)
    data = tomllib.loads(config.decode())
    if any(k in data for k in ("sandbox_mode", "sandbox_workspace_write", "profiles")):
        raise LifecycleError("reconcile legacy settings before applying permission choices")
    def table(parent, key):
        value = parent.get(key, {})
        if not isinstance(value, dict):
            raise LifecycleError("permission config requires tables, not scalar replacements")
        return value

    permissions = table(data, "permissions")
    profile = table(permissions, "foureyes-workspace")
    table(table(profile, "filesystem"), ":workspace_roots")
    table(profile, "network")
    table(data, "features")
    scopes = profile.get("filesystem", {}).get(":workspace_roots", {})
    network = profile.get("network", {})
    expected = choice["network"]
    if data.get("default_permissions") != "foureyes-workspace" or scopes.get(".") != choice["workspace"]:
        raise LifecycleError("reviewed config does not select the requested workspace access")
    if any(scopes.get(p) != a for p, a in choice["filesystem"].items()):
        raise LifecycleError("reviewed config does not implement the requested path access")
    if network.get("enabled", False) != (expected["mode"] != "off"):
        raise LifecycleError("reviewed config does not implement the requested network mode")
    if expected["mode"] != "off" and (network.get("domains") != expected["domains"] or data.get("features", {}).get("network_proxy") is not True):
        raise LifecycleError("reviewed network choice requires exact domains and an enabled proxy")
    if network.get("allow_local_binding", False) != expected["allow_local_binding"]:
        raise LifecycleError("reviewed config does not implement the local binding choice")
    readonly = table(permissions, "foureyes-readonly")
    table(table(readonly, "filesystem"), ":workspace_roots")
    ro_scopes = readonly.get("filesystem", {}).get(":workspace_roots", {})
    if readonly.get("extends") != "foureyes-workspace" or ro_scopes.get(".") != "read" or any(
            ro_scopes.get(p) != "read" for p, a in choice["filesystem"].items() if a == "write"):
        raise LifecycleError("readonly inheritance must narrow all project write choices")
    if any(a == "write" for a in ro_scopes.values()) or set(readonly.get("filesystem", {})) - {":workspace_roots"} or readonly.get("workspace_roots"):
        raise LifecycleError("readonly choices cannot add independent write grants or roots")
    if baseline is not None:
        expected_data = tomllib.loads(baseline.decode())
        expected_profile = expected_data["permissions"]["foureyes-workspace"]
        expected_readonly = expected_data["permissions"]["foureyes-readonly"]
        if set(profile) - set(expected_profile) or set(network) - set(expected_profile["network"]) or set(readonly) - set(expected_readonly):
            raise LifecycleError("reviewed choices cannot add unrequested inherited or network grants")
        fs = profile.get("filesystem", {})
        expected_fs = expected_profile["filesystem"]
        if profile.get("workspace_roots") != expected_profile.get("workspace_roots") or set(fs) != set(expected_fs):
            raise LifecycleError("reviewed choices cannot add unrelated filesystem grants or roots")
        if any(fs[k] != v for k, v in expected_fs.items() if k != ":workspace_roots"):
            raise LifecycleError("reviewed choices must preserve runtime and cache grants")
        if any(scopes.get(p) != a for p, a in expected_fs[":workspace_roots"].items()):
            raise LifecycleError("reviewed choices must preserve protected and private-path restrictions")
        if any(a != "deny" and p not in expected_fs[":workspace_roots"] for p, a in scopes.items()):
            raise LifecycleError("reviewed choices contain an unrequested project access grant")
        table(table(data, "shell_environment_policy"), "set")
        for key in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM"):
            if data.get("shell_environment_policy", {}).get("set", {}).get(key) != expected_data["shell_environment_policy"]["set"][key]:
                raise LifecycleError("reviewed choices must preserve project Git bindings")
