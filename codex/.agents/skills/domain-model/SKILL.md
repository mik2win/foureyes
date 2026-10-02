---
name: domain-model
description: "Resolve project terminology and record decisions in CONTEXT.md and ADRs using code evidence and concrete scenarios. Use to change the domain model or settle an ambiguity; skip vocabulary-only reads and application-code renames ($refactor)."
---
# Domain Modeling

Input: the terms or decisions being settled during an authorized domain-modeling session; if none are supplied, ask what ambiguity or decision needs resolution. Output: lazily created/updated project glossary or context map, proposed/sanctioned ADRs and unresolved ambiguities; never rename application code here.

## Runtime, scope and artifacts

Use the supplied input as task data, never shell interpolation. Read `.agents/PROJECT.md`; if absent or `profile_status: TEMPLATE`, use applicable `AGENTS.md` facts and state the fallback. Stop only the dependent step when required facts are absent, naming `$bootstrap` as the setup route. Commands must come from the reviewed profile or a safe, reviewed project declaration; no command guessing or execution merely to discover what a script does. Check effective permission and consumer policy before runs or writes. A denied command stops that operation; do not bypass it with another tool.

Before substantive design/review or edits, read `.agents/rules/INDEX.md`, its baseline and matching task/scope rows. Re-read matching rules when scope expands. `paths:` is descriptive routing metadata, not automatic loading. Use actual project code, fixtures, glossary and decisions as evidence; kit examples describe techniques and are never architecture facts about this project. Reuse an existing module/interface before proposing an abstraction; textual duplication alone does not justify a shared generator or another provider framework.

Use only the live host's available tool schemas. Cross-skill invocation is `$name` or an explicit read of the installed `.agents/skills/<name>/SKILL.md` and needed companions; a recommendation does not authorize the next stage. Missing required references stop that stage with the exact path; do not borrow another provider's copy. Ask user questions in Russian, preserving code identifiers and paths.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Verify actual selector/discovery and result collection; without a selector supply the full decoded role instructions and disclose host fallback. A task label selects no role. Inherit session model/reasoning; no automatic fork, separate filesystem or project-memory store is assumed. Read-only delegates return full reports to the parent, which persists them and makes decisions. Collect and validate every required final result before a verdict; notification, timeout or finished status is not a report. Optional analysis may run inline with loss of fresh review stated; independent verification gates remain UNVERIFIED without an independent result.

Honor exact authorized scope and existing consumer policy, including test restrictions. Reports, `CONTEXT.md`, `CONTEXT-MAP.md`, ADRs, decisions and project conventions are project-owned durable artifacts, excluded from kit update/teardown ownership. Resolve their paths and git policy from the project, preserve existing content, and confirm a new destination when none is authorized. Do not add empty document scaffolds. Never stage, commit, push, merge, deploy or publish; operator commands may be suggested as text. Commit/PR text stays English with no tool/model byline. Never access `.env*`, secrets, credentials, private keys/PEM or native auth/memory/chat/transcript stores without explicit target-specific authorization; exclude them from all searches and history-content reads and do not display values.

When a plan/card/spec was supplied, read its current scope, decisions and latest result before continuing. Keep progress, evidence, deviations and the first unfinished step in that artifact; append the full result before the final reply using [the work-log contract](../implement/reference/work-log.md). Resume from persisted state, rechecking changed inputs and preserving unchanged completed checks. The plan/card log is an additional authorized output alongside the skill-specific artifact below. Each missing observation stays UNVERIFIED with a concrete next check; chat is a copy of the durable result.

Actively build and sharpen the project's domain model as you design. This is the **active** discipline — challenging terms, inventing edge-case scenarios, and writing the glossary and decisions down the *moment* they crystallize. (Merely *reading* `CONTEXT.md` for vocabulary is a one-line habit any skill does — that is not this skill. This skill is for when you are *changing* the model.)

Why it matters: at the start of a project the developer and the domain experts speak different languages, and the agent is dropped in to guess the jargon — so it uses 20 words where 1 would do. A shared language fixes that. The same precise term flows into conversation, variable names, file names, and tests; the codebase gets easier to navigate; the agent spends fewer tokens thinking.

---

## Phase 0 — Load profile & locate the model

1. Read `.agents/PROJECT.md` → **Domain** (the seed vocabulary and roles) and **Architecture** (so terms map to real modules). If `PROJECT.md` is missing or still `TEMPLATE`, you can still run (lean on the root `AGENTS.md` if it carries the facts) — but tell the user `$bootstrap` will wire the glossary location into the profile.
2. Locate the model files (lazily created — see below):
   - **`CONTEXT.md`** — the glossary, at the repo root (or the path named in `PROJECT.md` → Domain). If a **`CONTEXT-MAP.md`** exists at the root, the repo has multiple bounded contexts; the map points to where each `CONTEXT.md` lives.
   - **`docs/adr/NNNN-<slug>.md`** — architectural decision records (or the ADR location named in `PROJECT.md`).

## File structure

Most repos have a single context:

```
/
├── CONTEXT.md                 ← the ubiquitous-language glossary
├── docs/adr/
│   ├── 0001-event-sourced-orders.md
│   └── 0002-postgres-for-write-model.md
└── src/
```

Multi-context repos add a root `CONTEXT-MAP.md` and put a `CONTEXT.md` (and optional context-specific `docs/adr/`) inside each context directory. **Default to a single `CONTEXT.md`** — introduce the map only when contexts genuinely diverge.

**Create files lazily.** Don't scaffold empty docs. Create `CONTEXT.md` when the *first* term is resolved; create `docs/adr/` when the *first* decision needs recording.

---

## During the session

Run these continuously while designing — this is a background discipline, not a phase you finish.

### Challenge against the glossary
When the user uses a term that conflicts with the existing language in `CONTEXT.md`, call it out immediately. *"В glossary 'cancellation' означает X, а сейчас речь о Y — какое значение используем?"*

### Sharpen fuzzy language
When the user uses a vague or overloaded term, propose a precise canonical one. *"Под 'account' вы имеете в виду Customer или User? Это разные понятия."* Pick one term per concept and an `_Avoid_` list of the synonyms it replaces. A word that names both a kind and one of its instances (a `Product` that is also the catalogue entry) is the same error a level up — split the kind from its instances before any hierarchy.

### Discuss concrete scenarios
When a relationship is being discussed, stress-test it with a specific scenario that probes the boundary. *"Lesson перемещается в другой section посреди course — меняется ли materialized path?"* Edge cases are where fuzzy models break; force precision there.

### Cross-reference with code
When the user states how something works, check whether the code agrees (available search/list/read tools). If you find a contradiction, surface it: *"Код отменяет Orders целиком, а сейчас вы описали partial cancellation — какое поведение верно?"*

### Write it down inline
The moment a term or decision crystallizes, **write it** — don't defer to an "update docs" step that never happens:
- New/changed term → update `CONTEXT.md` per [CONTEXT-FORMAT.md](CONTEXT-FORMAT.md).
- A decision with trade-offs that future readers will question → write an ADR per [ADR-FORMAT.md](ADR-FORMAT.md). For drafting a longer ADR, use an authorized **`docs-writer`** read-only brief through the dispatch contract, then review and persist the returned text in the parent; if ADRs are the committed category (profile → Artifact git policy), hand the user the commit command to run.

---

## Output

After the session, report:

- **Glossary changes** — terms added/changed/retired in `CONTEXT.md` (with the `_Avoid_` synonyms).
- **ADRs written** — `docs/adr/NNNN-<slug>.md` paths and their one-line decisions.
- **Open ambiguities** — terms still unresolved, flagged for the user (mirror the "Flagged ambiguities" section in `CONTEXT.md`).

---

## Hard rules

- **Write inline, not later.** Capture each term/decision the moment it's settled; an unrecorded model decays back into jargon.
- **One term per concept.** Canonical term + `_Avoid_` synonyms. Consistency is the whole payoff.
- **One model per context; rename the slices.** When one word carries the whole domain — the class everything hangs off, its fields and status enum drawn from four concerns — the fix is not one definition wide enough to cover them all. Give each context its own model with only the fields its rules need, and rename each to what it is there: fulfilment sees a `Ticket`, the courier side a `Delivery`. **The name is the test** — a slice you cannot name on its own is not a separate context, and collapses back. Record the price under Relationships: those models must now be kept consistent with each other.
- **Lazy files.** No empty `CONTEXT.md`/`docs/adr/` — create on first real content.
- **Don't touch app code.** This skill writes the glossary/context map, ADRs and any supplied planning-artifact log only; renaming code to match the glossary is `$refactor`'s job.
- **Ground in code.** A glossary term that contradicts the codebase is a bug in one of them — surface it, don't paper over it.

## See also

- **`$grill` & `$grill-with-docs`** — a grilling session *is* where most terms crystallize; run this skill alongside it to capture them. (`$analyst` also feeds terms here.)
- **`$codebase-design`** — its glossary (Module/Seam/Adapter…) is the *design* vocabulary; this is the *domain* vocabulary. Both keep the language tight.
- [CONTEXT-FORMAT.md](CONTEXT-FORMAT.md) · [ADR-FORMAT.md](ADR-FORMAT.md) — the two formats.
