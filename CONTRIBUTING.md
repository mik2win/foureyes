# Contributing to FourEyes

Thanks for looking. FourEyes ships project-local Claude Code and Codex bundles — so "contributing" mostly means writing prompts, rules, and hooks that survive contact with a weaker model than the one you tested on. This document covers the local checks, the conventions the kit holds itself to, and the few rules that are non-negotiable.

## Quick start

```bash
git clone https://github.com/mik2win/foureyes.git && cd foureyes
python3 tools/validate-kit.py --provider claude --stats
python3 tools/validate-kit.py --provider codex --stats
```

Use Python 3.11+ for the commands above. The provider-aware validator checks metadata, reference closure, hooks, JSON/TOML and portable paths. Missing required references are errors; do not add exemptions or stubs to make incomplete payloads pass. `--provider-root` selects an explicit payload/installed root. Run both commands before a PR. The current CI runs Claude validation and advisory shellcheck over `claude/hooks/`; the Codex command above is also required locally. With a compatible local Codex CLI, `--provider codex --native-policy` parses command rules without executing the request strings.

For a behavior change, exercise the actual product in a throwaway project with the relevant provider. Use only the selected release payload; never copy checkout infrastructure or development configuration. For Codex, preview/apply with the lifecycle CLI and inspect installed references, project ownership and recovery. Keep validation tooling, fixtures, generators and captured outputs outside the shipped product. No public recipe should require local-only files. A structural pass does not establish native trust, hook delivery, role/skill discovery, sandbox enforcement or model quality; record what remains unverified in the PR.

## The rules the kit holds itself to

These are the kit's own rules applied to the kit. A PR that breaks one will be asked to change.

**Warn by default; guard explicit boundaries.** Advisory hooks return warnings without blocking. Blocking belongs to reviewed command/path policy boundaries, not routine quality opinions. Codex must use the supported deny behavior; it does not simulate Claude's ask tier. Optional format/test/board automation starts OFF and requires exact project commands and explicit opt-ins. Review native hook activation rather than inferring it from installed scripts.

**Evidence over assertion.** Claims in skills, rules, and the README are expected to be checkable. "Should work" is not a smoke test. If you measured something, say what you measured and on what; if you didn't, don't imply you did. The kit deliberately publishes results that argue *against* it (`guide/en/evidence.md`) — keep that habit.

**Skills carry invariant logic only.** Every project-specific fact (stack, paths, commands, layers, domain) belongs in `PROJECT.md`, which bootstrap reconciles. If your change makes a skill know something about a particular stack, it probably belongs in a rule pack under the selected provider’s `_kit/rules-library/` instead.

**Mind the always-on budget.** Only `claude/rules/_generic/core.md` loads unconditionally, and three A/B rounds found that a *larger* always-on tier bought cost, not quality. Adding always-on text needs a reason beyond "it seems useful". Prefer a `paths:`-scoped rule, or a doc the rule points at.

**Respect provider invocation policy.** Among the original 49 workflows, 41 are manual and eight are implicit eligible; `migrate` and command skills are manual. Codex uses `agents/openai.yaml` policy and keeps model/effort overrides out of its role files. Do not infer live discovery from metadata.

**Respect the Claude listing budget.** Every model-invocable skill's `description` is spent on every request. `validate-kit.py --stats` prints the per-skill budget; the cap is 1536 characters and the validator warns within 10% of it. Most skills should carry `disable-model-invocation: true` (41 of 49 do) — the kit is manual-first on purpose.

**Put the slash command first in any copy-paste prompt.** Claude Code expands a slash command only when the message **starts** with it, so in a prompt pack the command is the first line **inside** the fenced block and headings, hand-offs and notes stay **outside** it. Get this wrong and the failure is silent — the skill never loads, nothing errors, and the session runs a lookalike procedure. [The measured case and its cost](guide/en/evidence.md#skills-are-manual-by-default--and-the-three-escape-hatches).

**Never publish code on the user's behalf.** Skills draft commands and commit/PR/MR text for the operator. Do not add a path that stages, commits, pushes or publishes. Instructions and literal command rules alone are not complete enforcement across flags, aliases, scripts, APIs and host tools; document coverage honestly. Never add a tool/model authorship field, byline or trailer to an artifact.

## Working on specific parts

| You're changing | Read first | Also update |
|---|---|---|
| a skill | Provider guidance: [`Claude`](claude/skills/writing-skills/SKILL.md), [`Codex`](codex/.agents/skills/writing-skills/SKILL.md) | the core/command/pack catalogs and source/installed layout in [`guide/en/reference.md`](guide/en/reference.md), `/which-skill`'s catalog, and any prose count (`N of the kit's M skills`) |
| an agent | Provider delegation guidance and [Codex dispatch](codex/.agents/docs/agent-dispatch.md) | verify actual selector, inherited restrictions and collected results |
| a rule | [`claude/_kit/rules-library/PACKS.md`](claude/_kit/rules-library/PACKS.md) | provider rule routing, pack metadata and actual installation scopes |
| a hook | the provider hook contract above | provider registrations, local dependencies and opt-in examples |
| the README or the guide | — | **both** languages: `README.md` + `README.ru.md`, `guide/en/*.md` + the matching `guide/ru/*.md` |

### Both languages, always

The README is the landing page — install first, everything else linked. Its long form lives in `guide/en/` (`reference.md`, `install.md`, `evidence.md`, `why.md`), which is repo documentation and is **not** installed as provider runtime material. Each English file has a Russian twin at the same filename under `guide/ru/`, and the pairs are kept in structural parity — same sections, same tables, same code blocks. If you change one and cannot write the other, say so in the PR and it will be translated; an out-of-sync pair is worse than an untranslated note. Code identifiers, paths, commands, config keys, and established domain terms stay in English inside the Russian text.

### Prose is not hard-wrapped

In markdown that a human reads rendered — both READMEs, `guide/**/*.md`, `CHANGELOG.md`, provider `docs/*.md`, the root policy files, and PR descriptions — one paragraph is **one line**. No wrapping at 80 or 100 columns; the renderer wraps, and a re-wrapped paragraph turns a one-word fix into a diff over every following line. Line breaks stay where they carry meaning: list items, table rows, code blocks, frontmatter. Commit messages are exempt — wrap those as usual.

## Commits and pull requests

Commit messages follow Conventional Commits with the touched area as scope:

```
feat(kit): …    fix(rules): …    docs(readme): …    refactor(skills): …
```

In the PR description, state what you changed, how you verified it, and what you did *not* verify. An honest "I ran the validator but did not exercise this in a real project" is more useful than silence.

## Reporting bugs and proposing skills

Use the [issue templates](.github/ISSUE_TEMPLATE). For a bug, include the provider and runtime version plus what the agent actually did versus what you expected. For a new skill, lead with the situation it serves — the core catalog has 50 skills, and the bar for another is that no existing one covers the case and `/which-skill` would genuinely mis-route without it.

## License

By contributing you agree that your contributions are licensed under the [MIT License](LICENSE).
