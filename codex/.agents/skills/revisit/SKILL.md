---
name: revisit
description: "Test a past decision's load-bearing assumptions against current evidence and record HOLDS, STRAINED, BROKEN or UNVERIFIED. Use for decision re-review; skip new technology selection ($select-tech), new ADRs ($domain-model) and code debt scans ($arch-health)."
---
# Revisit Decisions

Input: a past decision or ADR; empty means inventory decisions in the authorized project scope. Output: a durable assumption audit, checked HOLDS/STRAINED/BROKEN/UNVERIFIED states, tripwires and authorized ADR annotations or superseding records. Existing decision substance stays intact; no replacement implementation here.

## Runtime, scope and artifacts

Use the supplied input as task data, never shell interpolation. Read `.agents/PROJECT.md`; if absent or `profile_status: TEMPLATE`, use applicable `AGENTS.md` facts and state the fallback. Stop only the dependent step when required facts are absent, naming `$bootstrap` as the setup route. Commands must come from the reviewed profile or a safe, reviewed project declaration; no command guessing or execution merely to discover what a script does. Check effective permission and consumer policy before runs or writes. A denied command stops that operation; do not bypass it with another tool.

Before substantive design/review or edits, read `.agents/rules/INDEX.md`, its baseline and matching task/scope rows. Re-read matching rules when scope expands. `paths:` is descriptive routing metadata, not automatic loading. Use actual project code, fixtures, glossary and decisions as evidence; kit examples describe techniques and are never architecture facts about this project. Reuse an existing module/interface before proposing an abstraction; textual duplication alone does not justify a shared generator or another provider framework.

Use only the live host's available tool schemas. Cross-skill invocation is `$name` or an explicit read of the installed `.agents/skills/<name>/SKILL.md` and needed companions; a recommendation does not authorize the next stage. Missing required references stop that stage with the exact path; do not borrow another provider's copy. Ask user questions in Russian, preserving code identifiers and paths.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Verify actual selector/discovery and result collection; without a selector supply the full decoded role instructions and disclose host fallback. A task label selects no role. Inherit session model/reasoning; no automatic fork, separate filesystem or project-memory store is assumed. Read-only delegates return full reports to the parent, which persists them and makes decisions. Collect and validate every required final result before a verdict; notification, timeout or finished status is not a report. Optional analysis may run inline with loss of fresh review stated; independent verification gates remain UNVERIFIED without an independent result.

Honor exact authorized scope and existing consumer policy, including test restrictions. Reports, `CONTEXT.md`, `CONTEXT-MAP.md`, ADRs, decisions and project conventions are project-owned durable artifacts, excluded from kit update/teardown ownership. Resolve their paths and git policy from the project, preserve existing content, and confirm a new destination when none is authorized. Do not add empty document scaffolds. Never stage, commit, push, merge, deploy or publish; operator commands may be suggested as text. Commit/PR text stays English with no tool/model byline. Never access `.env*`, secrets, credentials, private keys/PEM or native auth/memory/chat/transcript stores without explicit target-specific authorization; exclude them from all searches and history-content reads and do not display values.

When a plan/card/spec was supplied, read its current scope, decisions and latest result before continuing. Keep progress, evidence, deviations and the first unfinished step in that artifact; append the full result before the final reply using [the work-log contract](../implement/reference/work-log.md). Resume from persisted state, rechecking changed inputs and preserving unchanged completed checks. The plan/card log is an additional authorized output alongside the skill-specific artifact below. Each missing observation stays UNVERIFIED with a concrete next check; chat is a copy of the durable result.

The supplied input names one decision to re-examine ("the choice of Redis for sessions", an ADR number) or is empty = inventory all recorded and load-bearing decisions and triage them.

## Principle

Code rots visibly; **decisions rot silently**. Every decision was correct *given its assumptions* — expected scale, team size, what the ecosystem offered, what the product needed. The code stays; the assumptions expire; nobody is notified. A codebase can be clean at every `path:line` and still be built on choices that stopped making sense two years ago.

The counterweight has a failure mode of its own: **relitigation**. Reopening settled decisions because a new session "would have chosen differently" destroys the stability that lets teams build. So this skill is an **assumption audit, not a preference audit**: a decision is reopened only when a *named load-bearing assumption* is shown false today, with evidence. "I'd have picked otherwise" is not grounds; "the library was chosen for feature X, which the stdlib has shipped natively since" is.

This skill **verdicts and routes** — the re-decision itself happens in the routed skill.

## Phase 0 — Load profile & inventory sources

1. Read `.agents/PROJECT.md` — **Stack**, **Architecture**, **Integrations**, **Plans location**. Missing or `TEMPLATE` → fall back to the root `AGENTS.md` (read explicitly when needed) when it carries those facts, proceeding on it and noting you're running without a kit profile; only if *neither* has them, **STOP**, run `$bootstrap` first.
2. Decision sources, in order of authority:
   - `docs/adr/` (or the ADR location in `PROJECT.md`) — recorded decisions.
   - The Plans location — `$select-tech` reports, `$rollout` strategies, archived plans with decision sections.
   - `CONTEXT.md` — terms that encode decisions.
   - **Undocumented decisions** — load-bearing choices visible only in code: the framework, the queue, the ORM, a pervasive pattern. No record ≠ no decision; it means the assumptions were never written down.
3. Recalled knowledge about any tool or library is **dated by construction** (`.agents/rules/_generic/core.md`) — and the revisiting agent is itself the stalest instrument in the room: its sense of "what people use now" froze at training time. That disqualifies it as a *source* and makes its own instinct one more assumption to test — every external fact in Phase 2 gets verified live, including the ones that feel certain.

## Phase 1 — Extract the load-bearing assumptions

For each decision in scope, state: **what was decided · when · what it assumed.**

- From an ADR: read its Context/Consequences; the assumptions are usually explicit.
- From an undocumented decision: **decision archaeology** — `git log` the introducing commit(s), the PR description if reachable, the state of the tree at the time. Write down the reconstructed assumptions and mark them **RECONSTRUCTED** (lower confidence — the bar for calling them broken is correspondingly higher, since you may have guessed the rationale wrong). Propose a retro-ADR via `$domain-model` so the next revisit doesn't re-dig.
- An assumption is load-bearing only if its falsity would have changed the decision. List 2–5 per decision, each **falsifiable** ("traffic stays under N", "no native alternative exists", "team stays at one squad") — vague assumptions can't be tested and don't count.

## Phase 2 — Test each assumption against today

**Predict before you peek** (`.agents/rules/_generic/core.md`): before checking, write the expected finding; a surprise is signal either way.

- **Internal evidence** (the repo can answer): current scale/usage numbers, call-site counts (`rg -n`), whether the pain the decision solved still exists, whether the constraint it honored still binds, churn around the decision's code. Fan out agents for breadth; every claim cites `path:line` or a command's output.
- **External evidence** (the world can answer — this is where research happens): is the dependency alive (issue tracker, release cadence, maintainer count — the `$select-tech` lens: the tracker over the README)? Has the ecosystem moved — language/ framework/platform now covering natively what the dependency was adopted for? Has a category-winner emerged since? Verify via available primary-source web retrieval **live, never from memory**. A broad landscape question needs explicitly authorized research through available web tools; report any absent research capability rather than invent a global skill; a testable "would our hard case work on Y now" routes to `$spike`.
- **User evidence** (only the user can answer): team size/shape changes, product direction, actual production numbers not visible in the repo. Ask via the available user-input tool — never assume the org held still.

## Phase 3 — Verdict per decision

| Verdict | Meaning | Action |
|---------|---------|--------|
| **UNVERIFIED** | required assumption evidence is missing | leave the decision in force; name the next check, never silently infer HOLDS |
| **HOLDS** | load-bearing assumptions verified true today | re-affirm: note "revisited YYYY-MM-DD — holds" on the ADR; no further work |
| **STRAINED** | an assumption is weakening but not false | set a **tripwire** — a measurable condition ("p95 > Xms", "library goes 12 months without a release", "second team forms") recorded on the ADR; do NOT reopen now |
| **BROKEN** | a named load-bearing assumption is false today, with evidence — an accumulated list of the tool's defects is not one unless a named defect blocks a named requirement | reopen — route in Phase 4 |

The **anti-relitigation gate**: a BROKEN verdict must cite the assumption verbatim and the evidence that falsifies it. Without both slots, do not reopen. Checked true assumptions yield HOLDS and checked weakening assumptions yield STRAINED; missing rationale or required current evidence yields UNVERIFIED. Do not mistake an absent falsifier for proof that a decision holds. Conversely, HOLDS must rest on *checked* assumptions, not on deference to the document: "the ADR says so" is not verification.

## Phase 4 — Route what's broken; record everything

| Reopened decision is about… | Route |
|-----------------------------|-------|
| A library/framework/service choice | `$select-tech` — fresh selection; the incumbent goes on the ballot with its **escape cost** priced in |
| Structure / module shape | `$arch-health` (find the leverage) or `$prepare` (change is known) |
| A service boundary (split/merge) | `$decompose` |
| Shipping the replacement | `$rollout` — a reversed decision is usually a risky migration |

Recording (via `$domain-model`): **never edit a past ADR's substance — supersede it** with a new ADR linking back ("supersedes ADR-NNNN; assumption X broken by Y"). History is how future sessions avoid re-digging. HOLDS/STRAINED annotations (revisit date, tripwires) are the only in-place additions. Apply file changes only with user confirmation.

## Output

`Write` the table below as a durable report to the **Plans location** from `PROJECT.md` (e.g. `<plans>/<YYYY-MM-DD>-revisit.md`; git policy per `PROJECT.md` → Artifact git policy) — tripwires are worthless if they die with the session — then present it:

```
## Decision Revisit — <scope>

| Decision (ADR/source) | Age | Load-bearing assumptions | Verdict | Evidence | Route |

### Reopened
- <decision> — assumption broken: "<verbatim>" — evidence: <fact> → $select-tech | $prepare | $decompose

### Tripwires set (STRAINED)
- <decision> — reopen when: <measurable condition>

### Undocumented decisions found
- <choice> — reconstructed assumptions … → retro-ADR proposed

### Unverified
- <decision> — missing assumption/evidence; next check: <concrete check>.

### Held
- <decision> — revisited, holds (assumptions checked: …)
```

## Hard rules

- **Assumption audit, not preference audit.** Reopen only on a named broken assumption with evidence; taste is never grounds.
- **Frustration is knowledge, not a verdict on the tool.** A list of a tool's defects is what operating it produces; a replacement looks clean because nobody has operated it yet. Reopen on a named defect blocking a named requirement — a list of learned defects is a tripwire, not a break.
- **HOLDS requires checking.** Re-affirming without testing the assumptions is ossification wearing a checkmark.
- **External facts verified live** — recalled library/ecosystem knowledge is dated by construction.
- **Supersede, never rewrite.** Past ADRs are history; changes land as new ADRs.
- **Verdict and route only** — the re-decision happens in `$select-tech` / `$prepare` / `$decompose`, not here.

## Cross-reference

- **`$select-tech`** — executes a reopened technology choice (incumbent on the ballot).
- **`$decompose`** — executes a reopened service-boundary decision.
- **`$domain-model`** — owns the ADR log this skill reads, annotates, and supersedes into.
- **`$arch-health`** — scans code for rot; this skill scans decisions for staleness. Its "sanctioned exception" check is the meeting point: what it must not relitigate, this skill is allowed to test.
- **`$retro`** — mines what *recurred*; this skill tests what was *assumed*.
