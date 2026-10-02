# Project Profile

> Single source of truth about THIS project for all Codex skills and agents. Generated/updated by `$bootstrap`. Skills read this file at start instead of hardcoding any project facts. Keep it short and factual — it is referenced often. Replace every `<...>` placeholder; delete sections that truly do not apply.
>
> Status: `TEMPLATE` → bootstrap sets this to `ACTIVE` once filled.

```yaml
profile_status: TEMPLATE   # ACTIVE after $bootstrap
schema_version: 1
```

---

## Identity

- **Name:** <project name>
- **Purpose:** <one line — what this project does>
- **Repo root:** `.` (project-relative; no machine-local absolute path)
- **Git host:** <github | gitlab | none>

## Domain

> Feeds the `$analyst` interview and the `$grill` loop. Be concrete — this is the business context, not the tech.

- **Domain:** <e.g. logistics tracking / restaurant SaaS / internal billing>
- **Stakeholders / roles:** <e.g. end user, tenant admin, super-admin>
- **Core concepts / vocabulary:** <key nouns of the domain a newcomer must know>
- **Glossary (CONTEXT.md):** <path, e.g. `CONTEXT.md` at repo root — the living ubiquitous-language glossary maintained by `$domain-model`; `n/a` until the first term is recorded>
- **ADR location:** <e.g. `docs/adr/` — architectural decision records, also `$domain-model`; `n/a`>
- **Audience:** <technical (developer — full-register questions and reports) | non-technical (describes outcomes, not implementations — plain-language questions, agent owns all technical decisions) | mixed>. Sets the conversation register per `docs/audience-altitude.md`; artifacts stay full-fidelity technical regardless.

## Stack

- **Languages:** <e.g. Python 3.13 / Ruby 3.4 + TypeScript>
- **Frameworks:** <e.g. Rails 8.1 + Inertia + React / FastAPI / none>
- **Datastore:** <e.g. PostgreSQL (UUID PKs) / SQLite / none>
- **Key libraries:** <the few libraries whose conventions matter: e.g. pandas, Pydantic, Action Policy, Zustand>
- **Package manager:** <project package manager>

## Commands

Exact reviewed shell strings; `n/a` means no command is configured. Skills must not guess. `{path}` and `{script}` are typed inputs, never raw shell interpolation. Recording a command does not authorize executing it or granting escalation.

| Key | Command |
|---|---|
| install | `n/a` |
| run | `n/a` |
| test | `n/a` |
| test:targeted | `n/a` |
| lint | `n/a` |
| format | `n/a` |
| board:status | `n/a` |
| board:lint | `n/a` |
| typecheck | `n/a` |
| build | `n/a` |
| deploy | `n/a` |
| browser-drive | `n/a` |
| remote-probe | `n/a` |

`browser-drive` is the exact local UI verification drive; `remote-probe` is read-only remote inspection, separately authorized. Record only non-secret prerequisites. Deploy and publish remain operator actions.

## Architecture

> The layer/module model and dependency direction. Skills use this to place code and to detect violations. Describe what is true, not an ideal.

- **Structure model:** <e.g. 5-layer (core→domain→services→infra→entry) / FSD / bounded contexts / flat>
- **Layers / modules:** <list with one-line responsibility each>
- **Dependency direction:** <e.g. downward only; siblings don't import siblings>
- **Where domain logic lives:** <e.g. service objects in app/services/<context>/>
- **Where NOT to put logic:** <e.g. no I/O in domain layer; no business logic in controllers>
- **Canonical exemplars:** <for each recurring kind of extension, the one file/directory to mirror — e.g. adapters: `src/adapters/<name>/`; CLI commands: `cli_commands/_report.py`. `n/a` if this project has no repeating shape. Used by `$scaffold` and `$audit-quality`.>
- **Wiring / registration points:** <where a new artifact of that kind must be registered (registry file, composition root, plugin manifest, DI wiring) **and the command that proves the registration took** — `<cli> --help`, a list subcommand, a route dump. `n/a` if nothing needs registering.>

## Rules

Read [rules/INDEX.md](rules/INDEX.md), then its baseline and relevant rows before edits or verdicts. `paths:` is manual routing metadata; directories do not activate their rule bodies.

- **Installed packs / project rules:** <selected entries reconciled into INDEX; none until installed>
- **Runtime / activation evidence:** <safe report path and level, or UNVERIFIED>

## Integrations

External services and their official docs; URLs are research references, not an allowlist or permission grant.

| Service | Docs URL |
|---|---|
| <service, or n/a> | <official URL, or n/a> |

Optional MCP connections are configured and authorized separately. Do not record credentials, import home connections, or claim that this profile activates a server.

## Plans / backlog

- **Plans location:** <e.g. .agents/plans/ — YYYY-MM-DD-<slug>.md>
- **Backlog / decomposition location:** <e.g. _backlog/ or backlog/<task>/>
- **Archive on done:** <e.g. _backlog/realised/ or n/a>
- **Issue tracker:** <local — markdown issues from `$to-issues`>
- **Issues directory:** <e.g. `_backlog/issues/` — `NNNN-<slug>.md`, the local issue tracker>
- **Small-debt register:** <e.g. `_backlog/small-debt-register.md` — one path-keyed row per verified, zero-consequence fix; created from `skills/close-epic/assets/small-debt-register.md` on first use, or `n/a` if the project keeps such rows in ledger clauses only>
- **Triage labels:** <the canonical `$triage` state machine, e.g. `needs-triage → ready → in-progress → done`, plus `blocked`>

## Artifact git policy

> Whether each kind of agent-generated artifact is kept **local** (gitignored — never pushed) or **committed** (shared in the repo). **The user chooses per category during `$bootstrap`**, with the trade-off explained. The agent never runs `git add`/`commit` regardless — this only controls what `.gitignore` excludes, so anything marked local cannot be pushed by anyone. `$bootstrap` appends the **local** locations to the project `.gitignore` (after confirmation). In each Policy cell below, the **first** option is the recommended default — bootstrap resolves it to one value.

| Artifact (skill) | Location | Policy |
|------------------|----------|--------|
| Briefs (`$discover`), specs (`$analyst`), plans & decomposition (`$prepare`), PRDs (`$to-prd`) | <plans / backlog location> | <local \| committed> |
| Issues (`$to-issues`, `$triage`) | <issues directory> | <local \| committed> |
| Handoff docs (`$handoff`); spike / arch-health / distill / decision-revisit / decomposition reports; grill alignment summaries | <plans / backlog location> | <local \| committed> |
| Glossary `CONTEXT.md` + ADRs (`$domain-model`) | <repo root / docs/adr/> | <committed \| local> |

## Deploy mapping

| Change touches… | Operator action |
|---|---|
| <change category, or n/a> | <reviewed command, or none> |

## Security / VCS policy

Instructions and enforcement are separate; read [docs/codex-runtime.md](docs/codex-runtime.md). No profile entry relaxes user/host policy.

- **Code-publish policy:** suggest-only; never run `git add` or `git commit`. Merge, push, publish, deploy and destructive actions are operator commands.
- **Forbidden commands:** <additional project restrictions, or n/a; map individually, never import broad allowlists>
- **Egress note:** <non-secret constraints, or n/a>
- **Effective permission profile / command rules:** <observed names and evidence path, or UNVERIFIED>
- **Hook opt-ins:** format, verify, board, skill_hint and stop_notification OFF in `.codex/hooks/automation.json`; optional events need reviewed wiring as well. Format/verify/board need exact Commands entries; board also needs installed `.agents/tools/lint-board.py`. Read the [hook contract](../.codex/hooks/README.md).

## Project skills

> Optional. Skills this project ships next to the kit's (not in `.kit-manifest.json`) — `$which-skill` routes to them from here, so the kit-owned router never needs a project edit. One line each: the command, what it does, and which kit skill it deepens or replaces. `$bootstrap` drafts it from skills already present in `.agents/skills/`. Delete the section if there are none.

- **`$<project-skill>`** — <what it does>. <Deeper than / replaces `/<kit-skill>` for …>

## Conventions notes

> Anything else a skill should respect that isn't in a rules file: e.g. "UI text in Russian, keys from locale files", "no README files", "commit prefix CRM-XX", "comments only for WHY".
