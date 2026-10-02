---
name: onboard
description: "Map an unfamiliar repository from safe observed behavior, one traced flow, history and boundaries. Use when joining or inheriting a codebase; skip one-feature research ($discover), architecture debt scans ($arch-health) and profile installation ($bootstrap)."
---
# Codebase Onboarding

Input: an unfamiliar repository, optionally a scoped flow; empty input means the current authorized repository. Output: one orientation report at the authorized Plans location or a confirmed ONBOARDING.md destination, plus a supplied artifact log. Application code and profile stay read-only; cold mode works without a profile.

## Runtime, scope and artifacts

Use the supplied input as task data, never shell interpolation. Read `.agents/PROJECT.md`; if absent or `profile_status: TEMPLATE`, use applicable `AGENTS.md` facts and state the fallback. Stop only the dependent step when required facts are absent, naming `$bootstrap` as the setup route. Commands must come from the reviewed profile or a safe, reviewed project declaration; no command guessing or execution merely to discover what a script does. Check effective permission and consumer policy before runs or writes. A denied command stops that operation; do not bypass it with another tool.

Before substantive design/review or edits, read `.agents/rules/INDEX.md`, its baseline and matching task/scope rows. Re-read matching rules when scope expands. `paths:` is descriptive routing metadata, not automatic loading. Use actual project code, fixtures, glossary and decisions as evidence; kit examples describe techniques and are never architecture facts about this project. Reuse an existing module/interface before proposing an abstraction; textual duplication alone does not justify a shared generator or another provider framework.

Use only the live host's available tool schemas. Cross-skill invocation is `$name` or an explicit read of the installed `.agents/skills/<name>/SKILL.md` and needed companions; a recommendation does not authorize the next stage. Missing required references stop that stage with the exact path; do not borrow another provider's copy. Ask user questions in Russian, preserving code identifiers and paths.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Verify actual selector/discovery and result collection; without a selector supply the full decoded role instructions and disclose host fallback. A task label selects no role. Inherit session model/reasoning; no automatic fork, separate filesystem or project-memory store is assumed. Read-only delegates return full reports to the parent, which persists them and makes decisions. Collect and validate every required final result before a verdict; notification, timeout or finished status is not a report. Optional analysis may run inline with loss of fresh review stated; independent verification gates remain UNVERIFIED without an independent result.

Honor exact authorized scope and existing consumer policy, including test restrictions. Reports, `CONTEXT.md`, `CONTEXT-MAP.md`, ADRs, decisions and project conventions are project-owned durable artifacts, excluded from kit update/teardown ownership. Resolve their paths and git policy from the project, preserve existing content, and confirm a new destination when none is authorized. Do not add empty document scaffolds. Never stage, commit, push, merge, deploy or publish; operator commands may be suggested as text. Commit/PR text stays English with no tool/model byline. Never access `.env*`, secrets, credentials, private keys/PEM or native auth/memory/chat/transcript stores without explicit target-specific authorization; exclude them from all searches and history-content reads and do not display values.

When a plan/card/spec was supplied, read its current scope, decisions and latest result before continuing. Keep progress, evidence, deviations and the first unfinished step in that artifact; append the full result before the final reply using [the work-log contract](../implement/reference/work-log.md). Resume from persisted state, rechecking changed inputs and preserving unchanged completed checks. The plan/card log is an additional authorized output alongside the skill-specific artifact below. Each missing observation stays UNVERIFIED with a concrete next check; chat is a copy of the durable result.

## Principle

Understanding is built from **behavior first, then structure, then history** — run it before reading it, trace one real flow before mapping all of them, and let `git log` tell you what the files can't: where the work happens, who knows it, and what everyone is afraid to touch. The output is a written map, because comprehension that stays in one session's head is re-paid by every next session.

Read-only on app code. The orientation report and any supplied planning-artifact log are the only authorized outputs; do not edit the profile or app code.

## Phase 0 — Context (works pre-bootstrap by design), and which mode you are in

Read `README`/`CONTRIBUTING`/docs index if present — as *claims to verify*, not facts: docs drift, code doesn't. Then pick the mode from whether the repo carries an active profile:

**Cold mode — no active `.agents/PROJECT.md` (missing or `profile_status: TEMPLATE`).** The default, and what this skill was built for: run the full suite of phases below and build the map from zero. Don't stop for the missing profile.

**Verification mode — an active `PROJECT.md` (plus `CONTEXT.md`, project rules, docs index).** The repo is already profiled, so **start from what exists, verify it against code, and report drift** rather than rediscovering from scratch: read the profile's architecture/module map and commands first, then run the phases as *checks* on those claims — does the entry point still live where the map says, does the stated test command still pass, does the traced flow still go through the layers the profile names. Every phase still runs; what changes is that each one starts from a claim instead of a blank page, and disagreement between doc and code is itself a finding. Do not edit the profile — this skill is read-only; drift goes into the report so the user (or `$bootstrap`) folds it back.

## Phase 1 — Surface scan (minutes)

- Manifest + lockfile → language, framework, the real dependency list (the framework in the lockfile beats the one in the README).
- CI config (`.github/workflows`, etc.) → how it's actually built/tested/deployed — checked CI configuration is evidence of declared commands; only observed runs prove current behavior.
- Top-level layout + entry points: `main`/`app`/`cli`/`server`/routes/jobs — what *kinds* of process exist (web, worker, cron, CLI)?
- Config surface: non-secret settings schemas, feature flags and code references to key names → the system's external knobs. Do not read environment files or secret values.

## Phase 2 — Run it before reading it

If a run/test command is discoverable (CI, README, manifest scripts) and safe (no prod credentials, no external writes), run the test suite and/or start the app and hit one endpoint/command. Observed behavior anchors everything you read next — and a suite that doesn't pass on a clean checkout is finding #1. If nothing runs safely, say so in the report (it's an onboarding cost every newcomer will pay).

## Phase 3 — Trace one real flow, end to end

Pick the most representative user-facing operation (from routes/CLI verbs) and trace it: entry → validation → domain logic → persistence → response/effects, citing `path:line` at each hop. One deep vertical teaches the architecture's *dialect* — layering, error style, DI wiring, naming — better than ten shallow horizontals. Where the repo is large, use authorized bounded read-only analysis with distinct lenses (by-entry-points, by-tests, by-config) through the dispatch contract, but trace the spine yourself: the spine is judgment, not sweep. Reconcile the trace against the Phase 2 run and mark each hop **observed** or **inferred**: reading misses the frames a framework injects — middleware, inherited callbacks, ORM hooks.

**Read the tests as documentation**: test names are the behavior vocabulary; fixtures show the domain objects' real shapes; what has *no* tests is the first danger-zone entry.

**When re-reading a method stops paying, frame it**: on paper, name each field it touches as a parameter, each mutation as a return value. A field overwritten before any read was never an input; a parameter you cannot name is a glossary candidate, not an "unclear" note.

## Phase 4 — History archaeology (the part files can't tell you)

```bash
git log --format="%an" | sort | uniq -c | sort -rn | head   # who holds the knowledge (bus factor)
git log --since="6 months ago" --diff-filter=M --name-only --format= | sort | uniq -c | sort -rn | head -20   # churn hotspots
git log --format="%ad" --date=short -1 -- <dir>             # per-area last-touched
```

- **Churn hotspots** = where the business actually lives (and where bugs cluster — churn × complexity is the best bug predictor available without running anything). Drop generated files, lockfiles and locale dumps, then say WHY each survivor churns — feature work, repeated fixing, or a mass edit that orients nobody.
- **Recent activity** = the current front: what the team is building now.
- **The untouched old code** = either finished-and-stable or feared — `git log --grep` for revert/hotfix language around it tells you which.
- Skim merged PR/commit messages for the last month — vocabulary, active concerns, and how much process the team really uses.

## Phase 5 — Seams, boundaries, weirdness

- Module map: the 5–10 real components and the dependency direction between them (delegate breadth to `arch-tracer`-style tracing where wiring is opaque).
- External surface: integrations, queues, storages — everything that leaves the process.
- **Load-bearing weirdness list**: everything that surprised you — the odd lock order, the duplicated constant, the hand-rolled thing a library usually does. Each entry is *"surprising, reason unknown — check `git log -L` before touching"* (`.agents/rules/_generic/core.md`: surprise is evidence of a constraint you can't see; never normalize on first contact).

## Phase 6 — The orientation report

Write to the plans location if PROJECT.md defines one, else offer `./ONBOARDING.md` (confirm before creating). In verification mode the report's most valuable section is the drift list — that is what the user folds back into the profile and rules. Structure:

```markdown
# <Repo> — orientation map (<date>)

## What this is · How to run/test (verified: <what you actually ran>)
## Architecture in 5 lines (+ the traced flow, path:line per hop)
## Drift vs docs (verification mode only)
- Claim from PROJECT.md / CONTEXT.md / project rules → current path:line evidence → which claim needs correction. Omit in cold mode.
## Hotspots (churn, filtered — with why each churns) · Current front · Bus factor
## Danger zones (untested / feared-old / weird-with-unknown-reason)
## External surface (integrations, storages, queues)
## Glossary candidates (domain terms → $domain-model)
## Open questions (what only the team can answer)
## Suggested next: $bootstrap (profile), $domain-model (glossary), $arch-health (debt scan)
```

Every claim observed (`path:line`, command output) or marked inferred. If `$bootstrap` runs next, this report is its input — offer to chain it.

## Hard rules

- **Run before you read; trace before you map; verify docs against code** — README claims are tier-Guessed until observed.
- **Read-only on app code**; never "fix" anything mid-onboarding — weirdness goes on the list, not into a diff.
- **Depth over coverage**: one flow traced to the bottom beats every directory skimmed. Say what you did NOT explore — a map that hides its edges misleads (`.agents/rules/_generic/core.md`).

## See also

- `$bootstrap` — turn the map into PROJECT.md; `$discover` — one capability, known repo; `$arch-health` — debt scan once oriented; `$domain-model` — capture the glossary.
