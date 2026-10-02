[← README](../../README.md) · **English** · [Русский](../ru/reference.md)

# FourEyes reference

## Providers and invocation

Each provider ships **50 core skills**, **16 roles** and **five packs**. Core means the 49 workflows plus `migrate`; conditional command skills and pack skills are counted separately. Claude Code invokes `/name` (put the command first in a copy-paste prompt). Codex invokes `$name` or uses `/skills`. Slash notation below refers to Claude; use the same name with `$` in Codex. [Official Codex invocation](https://learn.chatgpt.com/docs/build-skills).

Among the original workflows, 41 are manual and eight are implicit eligible: `bootstrap`, `close-epic`, `diagnose`, `epic-status`, `grill`, `preflight`, `triage`, `which-skill`. Claude uses `disable-model-invocation`; Codex uses `agents/openai.yaml` → `policy.allow_implicit_invocation`. `migrate` and all command skills are manual. Eligibility is metadata, not proof of live discovery or automatic execution. Invoking a skill does not authorize later stages or publication.

## Core skills

| Group | Names |
|---|---|
| Discovery and planning | `idea`, `discover`, `analyst`, `prepare`, `grill`, `grill-with-docs`, `spike`, `prototype`, `select-tech`, `prompt-master` |
| Build and verification | `implement`, `scaffold`, `tdd`, `test`, `test-spec`, `diagnose`, `code-review`, `refactor`, `audit-quality`, `audit-security`, `perf` |
| Architecture and knowledge | `onboard`, `api-design`, `threat-model`, `domain-model`, `codebase-design`, `arch-health`, `decompose`, `revisit`, `distill`, `clean-mvp`, `writing-skills` |
| Operations and routing | `deps`, `rollout`, `deploy`, `preflight`, `incident`, `retro`, `handoff`, `sweep`, `to-prd`, `to-issues`, `triage`, `epic-status`, `close-epic`, `which-skill` |
| Lifecycle and migration | `bootstrap`, `update-kit`, `teardown`, `migrate` |

Read source workflow bodies under [Claude skills](../../claude/skills/) or [Codex skills](../../codex/.agents/skills/); installed paths are `.claude/skills/<name>/` and `.agents/skills/<name>/`. Companions stay with their skill directory.

## Conditional command skills

| Name | Installation | Behavior |
|---|---|---|
| `commit` | Always | Draft English message and commands; operator stages/commits |
| `pr` | Reviewed GitHub host; migration also detects non-excluded source `pr.md` | Prepare PR text and suggest push/publication |
| `mr` | Reviewed GitLab host; migration also detects non-excluded source `mr.md` | Prepare MR text and suggest push/publication |

Claude installs command templates at `.claude/commands/{commit,pr,mr}.md`; Codex installs whole skill bundles at `.agents/skills/<name>/`. Custom source command behavior is preserved for manual review, never automatically executed or treated as permissions. [Claude templates](../../claude/_kit/templates/), [Codex bundles](../../codex/_kit/templates/commands/).

## Stack packs

Selected packs install only after assumptions, conventions and scopes are reconciled. Python and React/TS have rules but no pack skills. Codex uses namespaced identities to keep all variants; Claude pack names retain their source identities and overlapping destinations need explicit selection. Pack catalogs are [Claude PACKS.md](../../claude/_kit/rules-library/PACKS.md) and [Codex PACKS.md](../../codex/_kit/rules-library/PACKS.md).

| Pack | Claude pack skill names | Codex pack skill names |
|---|---|---|
| python | Rules only | Rules only |
| react-ts | Rules only | Rules only |
| postgres | `pg-checklist`, `postgres-reference` | `postgres-pg-checklist`, `postgres-postgres-reference` |
| ruby | `code-review`, `create-migration`, `create-service`, `llm-agent-reference`, `performance-audit`, `pg-checklist`, `rails-reference`, `rspec-reference`, `ruby-conventions-reference`, `ruby-idioms`, `security-audit`, `write-tests` | `ruby-code-review`, `ruby-create-migration`, `ruby-create-service`, `ruby-llm-agent-reference`, `ruby-performance-audit`, `ruby-pg-checklist`, `ruby-rails-reference`, `ruby-rspec-reference`, `ruby-ruby-conventions-reference`, `ruby-ruby-idioms`, `ruby-security-audit`, `ruby-write-tests` |
| rails | `code-review`, `rails-conventions-reference`, `rspec-reference`, `ui-ux-reference`, `write-tests` | `rails-code-review`, `rails-rails-conventions-reference`, `rails-rspec-reference`, `rails-ui-ux-reference`, `rails-write-tests` |

The packs supply 19 Codex skills (2 PostgreSQL, 12 Ruby, 5 Rails). An install with commit+pr and no pack skills has 52; with all pack skills, 71. Additional project skills or a different command selection change that total. Install review preserves scopes/exclusions and resolves Ruby/Rails/PostgreSQL collisions; copy order never selects policy. Packs are templates, not measured model-quality improvements.

## Agent roles

| Name | Purpose |
|---|---|
| `arch-tracer` | Trace dependencies and boundaries |
| `backlog-researcher` | Research backlog scope |
| `code-reviewer` | Review code correctness and maintainability |
| `completeness-critic` | Find missing coverage and obligations |
| `deep-analyzer` | Analyze a bounded technical question |
| `docs-writer` | Write addressed documentation |
| `finding-verifier` | Challenge reported findings |
| `idea-skeptic` | Challenge an idea before planning |
| `parallel-reviewer` | Review parallel work boundaries |
| `performance-analyzer` | Investigate measured performance |
| `plan-challenger` | Challenge implementation plans |
| `plan-verifier` | Verify plan completion |
| `quality-auditor` | Audit architectural quality |
| `security-reviewer` | Review security boundaries |
| `test-gap-finder` | Find missing test coverage |
| `test-writer` | Write tests within an assigned scope |

Claude definitions live in `.claude/agents/*.md`; bootstrap may prune irrelevant roles. Codex installs `.codex/agents/*.toml` with no kit model/effort overrides. Actual selection, inheritance and result collection must be observed in the host. A task label does not select TOML. Without a supported selector, the [dispatch contract](../../codex/.agents/docs/agent-dispatch.md) specifies a disclosed full-instruction fallback; independent-review gates still require independent results. Tool metadata and a read-only brief do not establish sandbox isolation.

## Recommended flows

| Situation | Workflow names (use `/` or `$`) |
|---|---|
| Feature | `discover` → `analyst` → `prepare` → `implement` → `code-review` + `test` |
| Risk before investment | `spike`, `prototype`, `select-tech` |
| Specification or plan alignment | `grill`, `grill-with-docs`, `domain-model` |
| Broad investigation | `prompt-master` → cards → `prepare` per card |
| Parallel waves | `prepare` → bounded `implement` work → `epic-status` |
| Completion and release preparation | `close-epic` → `preflight`; operator publishes |
| Operational learning | `incident`, `handoff`, `retro` |

Plans remain the durable source of scope/resume state. Findings use bounded evidence and severity; missing dependencies or unverified acceptance keep their gates open. Project artifact storage policy belongs in PROJECT, not in generic skills.

## Rules, hooks and reference material

Claude uses native scoped Markdown rules and `output-styles/review.md`. Codex explicitly routes `.agents/rules/INDEX.md`; Markdown `paths:` is routing metadata, not a native loader. Codex review formatting is an explicitly read [output contract](../../codex/.agents/docs/review-output.md). Native `.codex/rules/*.rules` are command policy, separate from Markdown guidance.

Claude ships nine shell hook handlers; Codex ships ten. They cover shell/patch guards, advisory secret scanning, session guidance, compaction, agent output checks and optional hints/format/verify/board behavior. Read exact registrations and dependencies in [Claude settings](../../claude/settings.template.json) and [Codex hook documentation](../../codex/.codex/hooks/README.md). Codex native delivery and trust must be reviewed; automation starts OFF. A hint is not an invocation, and a warn-only scan is not secret isolation.

Reference material lives under provider `docs/` (Codex `.agents/docs/`): failure modes, decision craft, self-knowledge, prompt patterns, audience register, observability and working with agents. Read only addressed references. [Claude kit catalog](../../claude/_kit/KIT.md), [Codex kit catalog](../../codex/_kit/KIT.md).

## Source and installed layout

```text
foureyes/
├── claude/                   → project/.claude/ (fresh staging)
│   ├── skills/, agents/, rules/, docs/, hooks/, schemas/
│   └── _kit/                 build-time packs and command templates
├── codex/
│   ├── .agents/              → project/.agents/ (reviewed lifecycle)
│   │   ├── skills/, rules/, docs/, schemas/, tools/
│   │   └── PROJECT.template.md → project/.agents/PROJECT.md
│   ├── .codex/               → project/.codex/ (reviewed lifecycle)
│   │   ├── agents/, hooks/, hooks.json, rules/
│   │   └── config.template.toml → project/.codex/config.toml
│   ├── AGENTS.snippet.md      → managed block in project/AGENTS.md
│   └── _kit/                 build-time packs and command bundles
├── tools/                    checkout operator/validation tools
├── guide/{en,ru}/            repository documentation
└── assets/                   branding
```

`_kit/` is build-time input, not a second installed runtime. Codex copies only declared files/sections through lifecycle ownership. Installed `.agents/tools/` supplies lint, lifecycle and migration helpers; Claude bootstrap conditionally installs project lint helpers from checkout `tools/`. The repository validator, guides, branding and GitHub configuration stay in the checkout. Installed BASE, backups and journals persist; cleanup is ledger-based. [Installation and recovery](install.md).

```sh
python3 tools/validate-kit.py --provider claude --stats
python3 tools/validate-kit.py --provider codex --stats
```
