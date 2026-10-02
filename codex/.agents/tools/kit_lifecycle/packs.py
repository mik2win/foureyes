"""Declarative pack parsing, safe evidence and reviewed installed mappings."""
from __future__ import annotations

import ast
import fnmatch
import json
import re
from pathlib import Path

from .safety import LifecycleError, canonical, checked, digest, files, read, relative, safe_name


def yaml_subset(text: str):
    """Read the shipped indentation-based YAML vocabulary, rejecting executable/unknown syntax.

    Supports mappings, sequences, quoted/plain scalars and empty arrays. This is deliberately
    not a general YAML loader; new release syntax needs an explicit parser change.
    """
    lines = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line or line.rstrip() != line:
            raise LifecycleError("unsupported YAML whitespace")
        lines.append((len(line) - len(line.lstrip()), line.lstrip()))

    def scalar(value):
        if value == "[]":
            return []
        if value.startswith("'") and value.endswith("'"):
            return value[1:-1].replace("''", "'")
        if value.startswith('"'):
            return json.loads(value)
        if value in {"true", "false"}:
            return value == "true"
        if re.fullmatch(r"\d+", value):
            return int(value)
        if value.startswith(("!", "&", "*", "|", ">", "[", "{")):
            raise LifecycleError("unsupported YAML scalar")
        return value

    def pair(value):
        match = re.match(r"^([a-z_][a-z0-9_-]*):(?: (.*))?$", value)
        if not match:
            raise LifecycleError("unsupported YAML mapping")
        return match.group(1), match.group(2)

    def mapping(index, indent, initial=None):
        result = {} if initial is None else initial
        while index < len(lines) and lines[index][0] == indent and not lines[index][1].startswith("- "):
            key, value = pair(lines[index][1])
            if key in result:
                raise LifecycleError("duplicate YAML key")
            index += 1
            if value is None:
                if index >= len(lines):
                    raise LifecycleError("empty YAML value")
                child_indent, child = lines[index]
                if child_indent < indent or (child_indent == indent and not child.startswith("- ")):
                    raise LifecycleError("empty YAML value")
                result[key], index = block(index, child_indent)
            else:
                result[key] = scalar(value)
        return result, index

    def block(index, indent):
        if not lines[index][1].startswith("- "):
            return mapping(index, indent)
        result = []
        while index < len(lines) and lines[index][0] == indent and lines[index][1].startswith("- "):
            value = lines[index][1][2:]
            index += 1
            if re.match(r"^[a-z_][a-z0-9_-]*: ", value):
                key, first = pair(value)
                item, index = mapping(index, indent + 2, {key: scalar(first)})
                result.append(item)
            else:
                result.append(scalar(value))
        return result, index

    if not lines:
        raise LifecycleError("empty pack metadata")
    result, end = block(0, lines[0][0])
    if end != len(lines):
        raise LifecycleError("unsupported YAML indentation")
    return result


def validate(value, schema: dict, document: dict, location="pack"):
    if "$ref" in schema:
        ref = document
        for part in schema["$ref"].split("/")[1:]:
            ref = ref[part]
        return validate(value, ref, document, location)
    if "oneOf" in schema:
        matches = 0
        for variant in schema["oneOf"]:
            try:
                validate(value, variant, document, location)
                matches += 1
            except LifecycleError:
                pass
        if matches != 1:
            raise LifecycleError(f"{location}: unsupported schema shape")
    expected = schema.get("type")
    types = {"object": dict, "array": list, "string": str}
    if expected and not isinstance(value, types[expected]):
        raise LifecycleError(f"{location}: expected {expected}")
    if "const" in schema and (type(value) is not type(schema["const"]) or value != schema["const"]):
        raise LifecycleError(f"{location}: unsupported version/provider")
    if "enum" in schema and value not in schema["enum"]:
        raise LifecycleError(f"{location}: unknown value")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or ("pattern" in schema and not re.search(schema["pattern"], value)):
            raise LifecycleError(f"{location}: invalid identity/path")
    if isinstance(value, dict):
        if any(key not in value for key in schema.get("required", [])):
            raise LifecycleError(f"{location}: missing required field")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False and set(value) - set(properties):
            raise LifecycleError(f"{location}: unknown fields")
        for key in value.keys() & properties.keys():
            validate(value[key], properties[key], document, f"{location}.{key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise LifecycleError(f"{location}: empty array")
        if schema.get("uniqueItems") and len({canonical(x) for x in value}) != len(value):
            raise LifecycleError(f"{location}: duplicate items")
        for item in value:
            validate(item, schema.get("items", {}), document, location)


def load_packs(source: Path) -> dict:
    library = "_kit/rules-library"
    schema = json.loads(read(source, library + "/pack.schema.json"))
    out = {}
    for path in sorted(checked(source, library).iterdir()):
        if not path.is_dir() or path.is_symlink():
            continue
        metadata = yaml_subset(read(source, f"{library}/{path.name}/pack.yaml").decode())
        validate(metadata, schema, schema)
        if metadata["name"] != path.name:
            raise LifecycleError("pack directory identity mismatch")
        folder = f"{library}/{path.name}"
        rules = [x if isinstance(x, str) else x["rule"] for x in metadata["installs"]]
        if len(set(rules)) != len(rules) or len({a["id"] for a in metadata["assumptions"]}) != len(metadata["assumptions"]):
            raise LifecycleError("duplicate rule/assumption identity")
        wanted = set(rules + metadata.get("templates", []))
        actual = {Path(x).name for x in files(source, folder + "/agents/rules")}
        if actual != wanted:
            raise LifecycleError(f"{path.name}: rule inventory mismatch")
        if any(a["rule_file"] not in wanted for a in metadata["assumptions"]):
            raise LifecycleError("assumption references missing rule")
        if read(source, folder + "/AGENTS.md") is None:
            raise LifecycleError("missing pack entry index")
        skills = metadata.get("skills", [])
        names = {s["name"] for s in skills}
        if len(names) != len(skills):
            raise LifecycleError("duplicate skill identity")
        actual_skills = {Path(x).parts[len(Path(folder).parts) + 2] for x in files(source, folder + "/agents/skills")}
        if names != actual_skills:
            raise LifecycleError("skill bundle inventory mismatch")
        for skill in skills:
            if skill["name"] != path.name + "-" + skill["source_name"]:
                raise LifecycleError("skill namespace mismatch")
            text = read(source, folder + "/agents/skills/" + skill["name"] + "/SKILL.md")
            if text is None or not re.search(r"^name: " + re.escape(skill["name"]) + "$", text.decode(), re.M):
                raise LifecycleError("missing/mismatched SKILL identity")
            if read(source, folder + "/agents/skills/" + skill["name"] + "/agents/openai.yaml") is None:
                raise LifecycleError("missing invocation policy")
        # Required companions are part of the bundle, even before a pack is selected.
        for rel in files(source, folder + "/agents/skills"):
            if not rel.endswith(".md"):
                continue
            content = read(source, rel).decode()
            for link in re.findall(r"\]\(([^) #]+)(?:#[^)]*)?\)", content):
                if link.startswith(("references/", "reference/")):
                    required = str(Path(rel).parent / relative(link))
                    if read(source, required) is None:
                        raise LifecycleError(f"missing required companion: {required}")
        out[path.name] = metadata
    def visit(name, trail):
        if name not in out or name in trail:
            raise LifecycleError("missing/cyclic pack dependency")
        for dep in out[name]["depends_on"]:
            visit(dep, trail + [name])
    for name in out:
        visit(name, [])
    return out


EXCLUDED = {".agents", ".codex", ".claude", "_backlog", "node_modules", "vendor", ".venv", "venv", "build", "dist", "__pycache__", ".cache"}


def probe_path(value):
    value = relative(value)
    if any(part in EXCLUDED for part in value.split("/")):
        raise LifecycleError("probe outside permitted source tree")
    return value


def connection_path(value):
    return bool(re.search(r"(?:database|connection|credentials|secrets)(?:[./_-]|$)", value, re.I))


def glob_match(value, pattern):
    # fnmatch handles within-directory wildcards; ** also matches zero directories.
    parts = pattern.split("/")
    values = value.split("/")
    def match(p, v):
        if not p:
            return not v
        if p[0] == "**":
            return match(p[1:], v) or bool(v and match(p, v[1:]))
        return bool(v and fnmatch.fnmatchcase(v[0], p[0]) and match(p[1:], v[1:]))
    return match(parts, values)


def probe(root: Path, spec: dict) -> dict:
    if "inspect" in spec:
        return {"status": "PENDING", "inspect": spec["inspect"]}
    if "any_of" in spec:
        children = [probe(root, x) for x in spec["any_of"]]
        statuses = {x["status"] for x in children}
        status = "PRESENT" if "PRESENT" in statuses else "ABSENT" if statuses == {"ABSENT"} else "UNKNOWN"
        return {"status": status, "signals": children}
    key = next((key for key in ("file", "glob", "path_exists") if key in spec), None)
    if not key or set(spec) - {key, "contains"}:
        raise LifecycleError("unknown probe form")
    value = probe_path(spec[key])
    try:
        paths = [value] if key != "glob" else [x for x in files(root, "", probe=True) if glob_match(x, value)]
        evidence, unknown = [], False
        for rel in paths:
            path = checked(root, rel)
            if not path.exists():
                continue
            if key == "path_exists":
                evidence.append({"path": rel})
                continue
            if connection_path(rel) or path.stat().st_size > 2_000_000:
                unknown = True
                continue
            data = read(root, rel)
            if data is None:
                continue
            if "contains" not in spec or spec["contains"] in data.decode("utf-8"):
                evidence.append({"path": rel, "hash": digest(data)})
        return {"signal": spec, "status": "PRESENT" if evidence else "UNKNOWN" if unknown else "ABSENT", "evidence": evidence}
    except (OSError, UnicodeError, LifecycleError):
        return {"signal": spec, "status": "UNKNOWN", "evidence": []}


def inspect_revision(root: Path) -> str:
    evidence = []
    for rel in files(root, "", probe=True):
        if connection_path(rel) or not (Path(rel).suffix in {".py", ".rb", ".ts", ".tsx", ".js", ".go", ".rs"}
                                        or Path(rel).name in {"Gemfile", "package.json", "pyproject.toml", "requirements.txt"}):
            continue
        try:
            if checked(root, rel).stat().st_size > 2_000_000:
                evidence.append([rel, "UNKNOWN"])
            else:
                evidence.append([rel, digest(read(root, rel))])
        except (OSError, LifecycleError):
            evidence.append([rel, "UNKNOWN"])
    return digest(canonical(evidence))


def paths_block(text: bytes) -> tuple[bytes, bytes]:
    content = text.decode("utf-8")
    if not content.startswith("---\n"):
        return b"", text
    end = content.find("\n---", 4)
    if end < 0:
        raise LifecycleError("malformed rule frontmatter")
    match = re.search(r"^paths:.*(?:\n(?:[ \t]+.*|- .*))?", content[:end], re.M)
    # Consume the entire indented/list value, not unrelated frontmatter fields.
    if not match:
        return b"", text
    lines = content[match.start():end].splitlines(keepends=True)
    selected = [lines[0]]
    for line in lines[1:]:
        if line.startswith((" ", "- ")):
            selected.append(line)
        else:
            break
    block = "".join(selected)
    start = match.start()
    return block.encode(), (content[:start] + content[start + len(block):]).encode()


def scopes_in(text: bytes) -> list[str]:
    block, _ = paths_block(text)
    if not block:
        return []
    value = block.decode().split(":", 1)[1].strip()
    if value and not value.startswith("-"):
        try:
            parsed = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            parsed = value
        return parsed if isinstance(parsed, list) else [parsed]
    return [line.strip()[2:].strip().strip('"\'') for line in value.splitlines() if line.strip().startswith("- ")]


def scope_rule(text: bytes, scopes: list[str]) -> bytes:
    if not scopes or any(not isinstance(x, str) for x in scopes):
        raise LifecycleError("selected rule needs explicit actual scopes")
    for value in scopes:
        probe_path(value)
    old, body = paths_block(text)
    new = ("paths: " + json.dumps(scopes) + "\n").encode()
    if old:
        return text.replace(old, new, 1)
    if body.startswith(b"---\n"):
        return body.replace(b"---\n", b"---\n" + new, 1)
    return b"---\n" + new + b"---\n" + body


def select(root: Path, source: Path, options: dict, previous: dict) -> tuple[list[dict], dict, list[dict]]:
    packs = load_packs(source)
    revision = inspect_revision(root)
    reports, assets, saved = [], [], {}
    selections = options.get("packs", previous.get("packs", {}))
    if set(selections) - set(packs):
        raise LifecycleError("unknown selected pack")
    for name, metadata in sorted(packs.items()):
        folder = f"_kit/rules-library/{name}"
        detect = probe(root, metadata["detect"])
        selection = selections.get(name, {})
        report = {"pack": name, "detect": detect, "reviews": {}, "selected": bool(selection.get("selected"))}
        reports.append(report)
        if not selection.get("selected"):
            continue
        if any(not selections.get(dep, {}).get("selected") for dep in metadata["depends_on"]):
            raise LifecycleError("selected pack missing selected dependency")
        decisions = selection.get("decisions", {})
        selection = json.loads(json.dumps(selection))
        selection["observations"] = {"detect": detect, "reviews": report["reviews"], "source_revision": revision}
        saved[name] = selection
        def accepted(key, evidence, source_hash, required=True):
            token = digest(canonical([metadata, key, evidence, source_hash, revision]))
            report["reviews"][key] = {"review_hash": token, "evidence": evidence, "status": "PENDING"}
            decision = decisions.get(key, {})
            ok = (decision.get("accepted") is True and decision.get("review_hash") == token
                  and decision.get("revision") and decision.get("evidence")
                  and decision.get("action") in {"adopt", "relax", "skip"})
            if ok:
                report["reviews"][key]["status"] = decision["action"].upper()
            return decision if ok else None
        entry = read(source, folder + "/AGENTS.md")
        entry_choice = accepted("entry", detect, digest(entry))
        prerequisites = []
        blocked_rules = set()
        for assumption in metadata["assumptions"]:
            evidence = probe(root, assumption["probe"])
            raw = read(source, folder + "/agents/rules/" + assumption["rule_file"])
            choice = accepted("assumption:" + assumption["id"], evidence, digest(raw))
            blocked = choice is None or choice["action"] == "skip"
            if assumption.get("scope") == "pack":
                prerequisites.append("PENDING" if choice is None else "SKIP" if blocked else "READY")
            elif blocked:
                blocked_rules.add(assumption["rule_file"])
        if any(x != "READY" for x in prerequisites) or entry_choice is None or entry_choice["action"] == "skip":
            report["status"] = "PENDING" if entry_choice is None or "PENDING" in prerequisites else "SKIP"
            continue
        overlapping = name in {"ruby", "rails", "postgres"} and any(
            other != name and other in {"ruby", "rails", "postgres"} and selections.get(other, {}).get("selected")
            for other in packs)
        if overlapping:
            composition = accepted("composition", {"packs": sorted(n for n in selections if selections[n].get("selected"))}, digest(entry))
            if composition is None or composition["action"] == "skip":
                report["status"] = "PENDING"
                continue
        routed = []
        for item in metadata["installs"]:
            rule = item if isinstance(item, str) else item["rule"]
            raw = read(source, folder + "/agents/rules/" + rule)
            evidence = {"status": "PRESENT"} if isinstance(item, str) else probe(root, item["probe"])
            if rule in blocked_rules or (evidence["status"] == "ABSENT" and not isinstance(item, str) and item["on_absent"] == "skip"):
                continue
            choice = accepted("rule:" + rule, evidence, digest(raw))
            if choice is None or choice["action"] == "skip":
                continue
            scopes = choice.get("scopes", [])
            if choice["action"] == "relax" and not choice.get("replacement"):
                raise LifecycleError("relax needs reviewed convention replacement, not scopes alone")
            content = choice.get("replacement", raw.decode()).encode()
            target = f".agents/rules/{name}/{rule}"
            current = read(root, target)
            old = previous.get("files", {}).get(target)
            if current is not None and isinstance(old, dict):
                local_scopes = scopes_in(current)
                if local_scopes and not choice.get("rescope"):
                    scopes = local_scopes
            transformed = scope_rule(content, scopes)
            assets.append({"target": target, "source": folder + "/agents/rules/" + rule,
                           "raw": raw, "content": transformed, "ownership": "kit-owned", "pack": name, "source_name": rule})
            routed.append((rule, scopes))
        skill_names = []
        for skill in metadata.get("skills", []):
            start = folder + "/agents/skills/" + skill["name"]
            for rel in files(source, start):
                raw = read(source, rel)
                assets.append({"target": ".agents/" + rel.split("/agents/", 1)[1],
                               "source": rel, "raw": raw, "content": raw, "ownership": "kit-owned",
                               "pack": name, "source_name": skill["source_name"]})
            skill_names.append(skill["name"])
        for template in metadata.get("templates", []):
            target = f".agents/rules/{name}/{template}"
            content = selection.get("templates", {}).get(template)
            if content is not None:
                raw = read(source, folder + "/agents/rules/" + template)
                assets.append({"target": target, "source": folder + "/agents/rules/" + template,
                               "raw": raw, "content": content.encode(), "ownership": "project-owned", "pack": name, "source_name": template})
                routed.append((template, scopes_in(content.encode())))
        # Retain accepted action boundaries while discarding build-time installation paragraphs.
        guidance = entry_choice.get("replacement") if entry_choice["action"] == "relax" else "\n\n".join(
            paragraph for paragraph in entry.decode().split("\n\n")
            if not paragraph.startswith(("#", "|")) and "build-time reading index" not in paragraph)
        if not guidance:
            raise LifecycleError("entry relaxation needs accepted guidance")
        guidance = guidance.replace("agents/rules/", name + "/").replace("agents/skills/", "../skills/")
        rows = []
        for line in entry.decode().splitlines():
            if not line.startswith("|") or "agents/rules/" not in line:
                continue
            match = re.search(r"agents/rules/([^\)]+)", line)
            selected = next((sc for rule, sc in routed if rule == match.group(1)), None)
            if selected is not None:
                cells = line.split("|")
                cells[3] = " " + ", ".join(f"`{x}`" for x in selected) + " "
                rows.append("|".join(cells).replace("agents/rules/", name + "/"))
        for skill in skill_names:
            rows.append(f"| Explicit ${skill} or addressed reference | [{skill}](../skills/{skill}/SKILL.md) | Accepted project task | Read bundle gates |")
        # Fill template context is routed only after actual facts were supplied.
        for template, scopes in routed:
            if template in metadata.get("templates", []):
                rows.append(f"| Project context | [{template}]({name}/{template}) | {', '.join(scopes)} | Project-owned facts |")
        report["index"] = f"## {name}\n\n{guidance}\n\n| When | Rule / skill | Actual scope | Sections / references |\n|---|---|---|---|\n" + "\n".join(rows) + "\n"
        report["status"] = "SELECTED"
    return assets, saved, reports
