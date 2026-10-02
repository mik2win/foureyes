"""Bounded advisory metadata scoring; does not activate or auto-invoke skills."""

import re

from common import ROOT, context, inside, secret_path


STOPWORDS = set("this that with from into have been will your just like some more than then there here what when where which while also only very please thanks okay well make made need want does doing dont cant about would could should going thing things really maybe again still much many over them they were because after before http https".split())


def frontmatter(text):
    match = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.S)
    if not match:
        return {}
    data, key = {}, None
    for line in match[1].splitlines():
        item = re.match(r"^([\w-]+):\s*(.*)$", line)
        if item:
            key, value = item.groups()
            data[key] = "" if value in {"", ">", ">-", "|", "|-"} else value.strip("\"'")
        elif key and line[:1].isspace():
            data[key] += " " + line.strip()
    return data


def hint(payload, settings):
    prompt = payload.get("prompt")
    if not isinstance(prompt, str) or not prompt:
        return {}
    folded, extra = prompt.casefold(), []
    synonyms = ROOT / ".codex/hooks/skill-hint.synonyms"
    if synonyms.is_file() and not synonyms.is_symlink():
        for line in synonyms.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = re.split(r" {2,}", line.strip(), maxsplit=1)
            if len(parts) < 2:
                parts = line.strip().split(maxsplit=1)
            if len(parts) == 2 and parts[0].casefold() in folded:
                extra.append(parts[1])
    tokens = sorted(set(re.findall(r"[a-z0-9-]{4,}", folded + " " + " ".join(extra))) - STOPWORDS)
    candidates, named = [], False
    directory = ROOT / ".agents/skills"
    if not directory.is_dir() or directory.is_symlink():
        return {}
    # No recursive walk, no outside symlink skill metadata and no body-token scoring.
    for child in sorted(directory.iterdir())[:200]:
        file = child / "SKILL.md"
        if (secret_path(child) or child.is_symlink() or file.is_symlink()
                or not inside(file.resolve()) or not file.is_file()):
            continue
        with file.open(encoding="utf-8") as stream:
            metadata = frontmatter(stream.read(16384))
        name = metadata.get("name", "").casefold()
        description = (metadata.get("description", "") + " " + metadata.get("when_to_use", "")).casefold()
        if not re.fullmatch(r"[a-z0-9-]+", name) or not description.strip():
            continue
        if re.search(r"(?:^|\s)\$" + re.escape(name) + r"(?![a-z0-9-])", folded):
            named = True
        description = description.split("do not trigger", 1)[0]
        before, sep, trigger = description.partition("trigger when")
        score, hits = 0, 0
        for token in tokens:
            def hit(value):
                return token in value or len(token) >= 6 and token[:5] in value
            weight = 3 if hit(name) else 2 if sep and hit(trigger) else 1 if hit(before) else 0
            score += weight
            hits += bool(weight)
        if score >= int(settings.get("skill_hint_min_score", 5)) and hits >= int(settings.get("skill_hint_min_hits", 2)):
            candidates.append((score, name, " ".join(before.split())[:110]))
    if named or not candidates:
        return {}
    message = "Candidate skills (advisory metadata match; preserve manual invocation and workflow stage gates):\n"
    message += "\n".join("  $" + name + " — " + desc for _, name, desc in sorted(candidates, key=lambda x: (-x[0], x[1]))[:2])
    if extra:
        message += "\nLocal synonym map contributed terms; adjust .codex/hooks/skill-hint.synonyms if needed."
    return context("UserPromptSubmit", message)
