---
name: distill
description: "Mine recurring code conventions, decide BLESS, UNIFY, BAN or DEEPEN and install approved project rules with explicit routes. Use to codify implicit house style; use $arch-health for structural debt, $sweep for site migration and $bootstrap for initial profiling."
---
# Distill Patterns

Input: an optional source subtree or convention dimension; empty means the project source scope. Output: a durable cited pattern inventory plus an authorized batch of project conventions, examples and explicit INDEX routes. Resolve conflicting scopes and winners before installing; site migration routes out.

## Runtime, scope and artifacts

Use the supplied input as task data, never shell interpolation. Read `.agents/PROJECT.md`; if absent or `profile_status: TEMPLATE`, use applicable `AGENTS.md` facts and state the fallback. Stop only the dependent step when required facts are absent, naming `$bootstrap` as the setup route. Commands must come from the reviewed profile or a safe, reviewed project declaration; no command guessing or execution merely to discover what a script does. Check effective permission and consumer policy before runs or writes. A denied command stops that operation; do not bypass it with another tool.

Before substantive design/review or edits, read `.agents/rules/INDEX.md`, its baseline and matching task/scope rows. Re-read matching rules when scope expands. `paths:` is descriptive routing metadata, not automatic loading. Use actual project code, fixtures, glossary and decisions as evidence; kit examples describe techniques and are never architecture facts about this project. Reuse an existing module/interface before proposing an abstraction; textual duplication alone does not justify a shared generator or another provider framework.

Use only the live host's available tool schemas. Cross-skill invocation is `$name` or an explicit read of the installed `.agents/skills/<name>/SKILL.md` and needed companions; a recommendation does not authorize the next stage. Missing required references stop that stage with the exact path; do not borrow another provider's copy. Ask user questions in Russian, preserving code identifiers and paths.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Verify actual selector/discovery and result collection; without a selector supply the full decoded role instructions and disclose host fallback. A task label selects no role. Inherit session model/reasoning; no automatic fork, separate filesystem or project-memory store is assumed. Read-only delegates return full reports to the parent, which persists them and makes decisions. Collect and validate every required final result before a verdict; notification, timeout or finished status is not a report. Optional analysis may run inline with loss of fresh review stated; independent verification gates remain UNVERIFIED without an independent result.

Honor exact authorized scope and existing consumer policy, including test restrictions. Reports, `CONTEXT.md`, `CONTEXT-MAP.md`, ADRs, decisions and project conventions are project-owned durable artifacts, excluded from kit update/teardown ownership. Resolve their paths and git policy from the project, preserve existing content, and confirm a new destination when none is authorized. Do not add empty document scaffolds. Never stage, commit, push, merge, deploy or publish; operator commands may be suggested as text. Commit/PR text stays English with no tool/model byline. Never access `.env*`, secrets, credentials, private keys/PEM or native auth/memory/chat/transcript stores without explicit target-specific authorization; exclude them from all searches and history-content reads and do not display values.

When a plan/card/spec was supplied, read its current scope, decisions and latest result before continuing. Keep progress, evidence, deviations and the first unfinished step in that artifact; append the full result before the final reply using [the work-log contract](../implement/reference/work-log.md). Resume from persisted state, rechecking changed inputs and preserving unchanged completed checks. The plan/card log is an additional authorized output alongside the skill-specific artifact below. Each missing observation stays UNVERIFIED with a concrete next check; chat is a copy of the durable result.

The supplied input optionally scopes the mining to a subtree or a dimension ("error handling in the API layer"); empty = the whole codebase, all dimensions below.

## Principle

Every codebase teaches by example — and its next contributor is an agent that learns the house style from whatever code it happens to read. If three error-handling styles coexist, generated code picks one at random; if the dominant example is bad, **every generated line copies the rot forward**. Consistency isn't aesthetics: it's the difference between a codebase that compounds and one that decays with each addition.

This skill closes the loop: **mine** the recurring patterns actually present, **verdict** each one deliberately instead of letting frequency decide, and **install** the verdicts where they change behavior — always-on rules, `CONTEXT.md`, reference examples. The kit's rule packs carry the *stack's* conventions; this skill extracts the *project's own*, which no pack can know.

It decides and codifies. Code changes (unification, deepening) route out.

## Phase 0 — Load profile

1. Read `.agents/PROJECT.md` — **Architecture**, **Conventions**, **Plans location**. Missing or `TEMPLATE` → fall back to the root `AGENTS.md` (read explicitly when needed) when it carries those facts, proceeding on it and noting you're running without a kit profile; only if *neither* has them, **STOP**, run `$bootstrap` first.
2. Read `.agents/rules/INDEX.md` and the rules routed for the mining dimensions and current file scope. Re-read applicable entries when scope expands; report an unrouted rule rather than loading the whole library. Existing conventions are not re-mined. A mined pattern contradicting a routed rule is a conflict for the user to resolve; record both scopes and their authority.
3. Read `CONTEXT.md` if present — patterns get named in the project's language.

## Phase 1 — Mine (fan out)

Mine along dimensions using authorized read-only finders or bounded inline analysis. For multi-finder merging request a batch with `scope` and `findings` per `.agents/schemas/finding.schema.json`, preserve severity/effort and collect every final result before deciding:

error handling & propagation · construction/wiring (DI, factories, composition root) · how modules address each other (import shapes, layering idiom) · data access · validation placement · naming & file organization · test structure (arrange/act/assert idiom, fixtures, fakes-vs-mocks) · async/concurrency idiom · logging & observability · config access · dynamic dispatch & metaprogramming (verdict against `.agents/rules/_generic/code.md`: a declared, enumerable DSL seam is BLESS material; scattered runtime name-construction is BAN with the static replacement — registry table or committed codegen — named).

Each finder reports *pattern candidates*: a recurring shape with **every occurrence cited `path:line`**. The floor is **3 occurrences** — below that it's an incident, not a convention (report 2-site near-patterns separately as "emerging", no verdict). For each candidate also report the **counter-occurrences**: sites doing the same job a different way. Frequency counts come from `rg -c`-style evidence, not impression.

## Phase 2 — Verdict each pattern

Frequency describes; it does not prescribe. For each mined pattern, decide:

- **BLESS** — dominant and good: codify it. The best in-repo occurrence becomes the worked GOOD example.
- **UNIFY** — 2+ competing conventions for the same job (the *fork tax*: every reader and every generation pays it). Pick the winner **with the user** (the available user-input tool), on evidence: which the stack rules favor, which the newer code uses, which is deeper per `$codebase-design`, migration cost each way. Codify the winner; route the migration of the loser's sites to `$sweep`.
- **BAN** — dominant but harmful: codify the *replacement*, never a bare prohibition — a ban without a named alternative just breeds a third variant. Route existing sites to `$sweep` (mechanical) or `$arch-health` (structural).
- **DEEPEN** — a copy-paste family: the same logic re-implemented with variations wants to be one deep module (`$codebase-design`). Route to `$refactor` (small, local) or `$prepare` (cross-cutting).

**Intent gate before any BAN or UNIFY-against verdict** (`.agents/rules/_generic/core.md`: surprising code is load-bearing until proven decorative; your prior for "idiomatic" is the training mean, not this repo): check `git log` on representative sites and `docs/adr/` for a reason the pattern is deliberate. A **sanctioned exception** — an ADR or a rule that blesses it — is intent, not rot: leave it, or route the disagreement to `$revisit`. Weird-but-consistent beats familiar-but-foreign.

## Phase 3 — Install (with the reviewed batch authorized)

Show the proposed file changes, winners, references and INDEX rows first. Apply after the user confirms the batch, or within an earlier authorization that names this exact batch; do not ask again for the same authorized action. Placement follows `$writing-skills`' altitude call — **always-on context is precious**:

- **Rule** (`.agents/rules/<name>.md`, `paths:` routing metadata): the invariant only — a few imperative lines plus ONE GOOD / ONE BAD example **taken from this repo** (`path` cited). Must-apply-on-every-matching-edit things only.
- **Reference skill** (`.agents/skills/<name>-conventions/SKILL.md`, on-demand): the heavy version — many worked examples, edge cases — when the rule would otherwise bloat. **Measure before splitting.** Compare bytes of conditionally needed examples and prose against the whole rule in this project; split only when reduced reading justifies two files, a maintained link and another place to drift. Do not inherit another project's historical autoload numbers.
- **`CONTEXT.md`** via `$domain-model`: when the pattern names a domain concept.
- **Scaffold / codemod**: a BLESSed *structural* pattern may install as a committed generator template (greppable codegen, per `.agents/rules/_generic/code.md` — never runtime magic); a UNIFY/BAN verdict hands `$sweep` a ready codemod spec (the FROM → TO pair + suggested tool), not prose.
- **Automation, when the convention is mechanically decidable**: a rule a script, generator, or template can enforce belongs there, and the document shrinks to a pointer at the command — prose alone is not followed reliably, at any level of seniority. Then test the automation: silent partial failure is its failure mode.
- **Report**: `Write` the full inventory to the Plans location (`<plans>/<YYYY-MM-DD>-distill.md`) so verdicts survive the session (git policy per `PROJECT.md` → Artifact git policy).

Install a route in `.agents/rules/INDEX.md` for each project-owned Markdown rule: task condition, repository-relative scope and reference read gate. Check the intended matches and near misses by permitted file listing. `paths:` alone does not load a rule. Preserve existing routes and project policy; if scopes conflict, present both and resolve precedence with the user before installing. Prose discipline never becomes a command execpolicy rule. Project-specific rules stay in this project, never back in kit packs.

## Output

```
## Pattern Inventory — <scope>

| Pattern | Dimension | Sites (for/against) | Verdict | Installed as | Route |

### Blessed & installed
- <pattern> — rule `.agents/rules/<name>.md` plus INDEX route (exemplar: `path:line`)

### Unified (winner chosen)
- <job>: <winner> over <loser> (N vs M sites) — migration → $sweep

### Banned (replacement named)
- <pattern> → <replacement> — sites → $sweep | $arch-health

### Deepening candidates
- <family> (N variants) → $refactor | $prepare

### Emerging (< 3 sites, no verdict) · Contradictions with installed rules
```

## Hard rules

- **3+ cited occurrences** or it isn't a pattern. Every count grounded in search output.
- **Frequency never auto-wins.** Dominant-and-bad gets banned; the verdict is a decision, not a tally.
- **Intent gate before banning.** Check git history and ADRs; sanctioned exceptions stand (disagreement → `$revisit`).
- **Every BAN names its replacement.**
- **Install only with the reviewed batch authorized**, at the right altitude — lean always-on rules, heavy reference on-demand.
- **Codify here, migrate elsewhere.** Site changes go to `$sweep` / `$refactor` / `$prepare` — never applied in this skill.

## Cross-reference

- **`$sweep`** — executes a UNIFY/BAN migration mechanically, with inventory + re-scan.
- **`$arch-health`** — hunts *structural* rot; this skill hunts *conventional* drift. Complementary periodic scans.
- **`$codebase-design`** — the depth vocabulary behind DEEPEN verdicts.
- **`$refactor`** — applies small deepenings; reads the rules this skill installs.
- **`$revisit`** — where a mined pattern collides with a recorded decision.
- **`$retro`** — folds *process* lessons into rules; this skill folds *code* patterns.
- **`$writing-skills`** — the rule-vs-skill altitude call Phase 3 follows.
