---
name: arch-health
description: "Scan architecture debt, verify findings and rank deepening opportunities in a durable report. Use for a health check of a tree or subsystem; skip diff cleanup ($refactor), correctness review ($code-review) and planning one known change ($prepare)."
---
# Architecture Health

Input: an optional subtree/theme; empty means the source scope in the active project facts. Output: a durable ranked architecture report with coverage, evidence, pending verification and drift at the Plans location. Propose changes only; no source edits, automatic cleanup campaign or rewrite verdict.

## Runtime, scope and artifacts

Use the supplied input as task data, never shell interpolation. Read `.agents/PROJECT.md`; if absent or `profile_status: TEMPLATE`, use applicable `AGENTS.md` facts and state the fallback. Stop only the dependent step when required facts are absent, naming `$bootstrap` as the setup route. Commands must come from the reviewed profile or a safe, reviewed project declaration; no command guessing or execution merely to discover what a script does. Check effective permission and consumer policy before runs or writes. A denied command stops that operation; do not bypass it with another tool.

Before substantive design/review or edits, read `.agents/rules/INDEX.md`, its baseline and matching task/scope rows. Re-read matching rules when scope expands. `paths:` is descriptive routing metadata, not automatic loading. Use actual project code, fixtures, glossary and decisions as evidence; kit examples describe techniques and are never architecture facts about this project. Reuse an existing module/interface before proposing an abstraction; textual duplication alone does not justify a shared generator or another provider framework.

Use only the live host's available tool schemas. Cross-skill invocation is `$name` or an explicit read of the installed `.agents/skills/<name>/SKILL.md` and needed companions; a recommendation does not authorize the next stage. Missing required references stop that stage with the exact path; do not borrow another provider's copy. Ask user questions in Russian, preserving code identifiers and paths.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Verify actual selector/discovery and result collection; without a selector supply the full decoded role instructions and disclose host fallback. A task label selects no role. Inherit session model/reasoning; no automatic fork, separate filesystem or project-memory store is assumed. Read-only delegates return full reports to the parent, which persists them and makes decisions. Collect and validate every required final result before a verdict; notification, timeout or finished status is not a report. Optional analysis may run inline with loss of fresh review stated; independent verification gates remain UNVERIFIED without an independent result.

Honor exact authorized scope and existing consumer policy, including test restrictions. Reports, `CONTEXT.md`, `CONTEXT-MAP.md`, ADRs, decisions and project conventions are project-owned durable artifacts, excluded from kit update/teardown ownership. Resolve their paths and git policy from the project, preserve existing content, and confirm a new destination when none is authorized. Do not add empty document scaffolds. Never stage, commit, push, merge, deploy or publish; operator commands may be suggested as text. Commit/PR text stays English with no tool/model byline. Never access `.env*`, secrets, credentials, private keys/PEM or native auth/memory/chat/transcript stores without explicit target-specific authorization; exclude them from all searches and history-content reads and do not display values.

When a plan/card/spec was supplied, read its current scope, decisions and latest result before continuing. Keep progress, evidence, deviations and the first unfinished step in that artifact; append the full result before the final reply using [the work-log contract](../implement/reference/work-log.md). Resume from persisted state, rechecking changed inputs and preserving unchanged completed checks. The plan/card log is an additional authorized output alongside the skill-specific artifact below. Each missing observation stays UNVERIFIED with a concrete next check; chat is a copy of the durable result.

Invest in the design of the system *every day*. Agents accelerate coding — and therefore software entropy — so codebases get complex at an unprecedented rate. This skill is the counterweight: scan for where the code is becoming a ball of mud, surface the highest-leverage **deepening opportunities**, and route the chosen one to real cleanup. Run it regularly, not once.

The supplied input optionally scopes the scan to a subtree (a module path) or theme ("the services layer", "anything touching billing"); empty = the whole codebase per `PROJECT.md` → Architecture.

This skill **proposes** — it does not apply edits. The fix happens in `$refactor` (small) or `$prepare`→`$implement` (large), so changes go through the kit's normal verification.

---

## Phase 0 — Load profile

Verify the available search/web/delegation schemas before any dependent step; use the shared runtime contract above.

1. Read `.agents/PROJECT.md` — **Architecture** (layers, module map, dependency direction, where domain logic lives / must not live), **Commands**, and **Plans location** (where the findings report is saved). If missing or `TEMPLATE`, fall back to the root `AGENTS.md` (read explicitly when needed) when it carries the architecture/commands — proceed on it, noting you're running without a kit profile. Only if *neither* has those facts, **STOP** and tell the user to run `$bootstrap` first.
2. Read `.agents/rules/_generic/code-quality.md` and stack rules explicitly selected through INDEX for the scan scope — layer/boundary rules are the violations you're hunting.
3. If `CONTEXT.md` exists, read it so findings are named in the project's vocabulary.
4. Read **`.agents/skills/codebase-design/SKILL.md`** (+ `DEEPENING.md`; `WHEN-TO-CUT.md` before a finding proposes a new seam) for the deep-module vocabulary — every finding is phrased in it (shallow module, leaky interface, misplaced seam, information leakage…).

---

## Phase 1 — Scan (fan out)

Map the codebase against the smells in `$codebase-design` → DEEPENING.md. For a large tree, prefer authorized bounded read-only delegation; otherwise scan the declared scope inline and report the coverage limit:

**First, cheap evidence (stack-neutral, no profile facts needed) to steer the fan-out:**
- `git log --format= --name-only --since='6 months ago' | sort | uniq -c | sort -rn | head` — churn hotspots: the files that change most are where entropy concentrates; they seed which subtrees to scan first.
- For a candidate module, `rg -n` its public symbols across the tree to count call sites — that call-site count is the **leverage** number Phase 2 ranks on.
- **Co-change probe** — file pairs that keep shipping together, which no import graph shows: `git log --no-merges --format='%H' --name-only --since='6 months ago' | awk '/^[0-9a-f]{40}$/{if(c>=2&&c<=20)for(i=1;i<c;i++)for(j=i+1;j<=c;j++)print a[i]" + "a[j];c=0;next} NF{a[++c]=$0}' | sort | uniq -c | sort -rn | head` Guards are not optional: the 20-file cap drops sweeps and renames, `co(A,B) / min(freq A, freq B)` drops hub files, under 5 co-commits is noise, and pairs coupled by construction (a source and its own test, manifest↔lockfile, generated or translated files) are excluded. Report only pairs crossing a boundary `PROJECT.md` names that no import path explains — an explained pair is `arch-tracer`'s. A top count of ≤2, a squash-merged history, or subjectless commits mean the probe found nothing, and nothing is the report; `$decompose` runs its confirmatory form over a boundary that already exists.
- Regrouped by commit, that same log gives the two history smells of `DEEPENING.md`: one file in commits with unrelated subjects is **divergent change**, a cluster that always moves together is **shotgun surgery**. And never write that two things are "coupled" without the change that couples them — coupled(A, B, Δ) means changing A for Δ forces changing B, Δ read off those same commit subjects.
- Where the profile names events or a message bus, list the emitters and the subscribers, draw one edge per event name and look for a cycle: a chain nobody can point at in one file is a finding, not a redesign.
- Shallow clone or no history? Skip the churn step and rely on the agent fan-out below.

**Profile drift check (cheap, piggybacks on this periodic run).** `PROJECT.md` goes stale silently as the codebase evolves — and every kit skill trusts it. Verify its load-bearing facts against reality: the named layer/module directories still exist (permitted file listing), the test/lint command declarations still resolve to existing project tools (inspect declarations first; run a reviewed help/version command only when known safe, never a full run here), the listed integrations still appear in the code. Report each divergence as a **Profile drift** row (fact → reality, `path` evidence) and suggest the `PROJECT.md` correction — apply only on user confirmation. Structural drift (renamed layers, new stack) → recommend `$update-kit` re-adapt instead of piecemeal edits.

- **`arch-tracer`** agent — trace data flow & dependencies through each layer/module; report **layer violations** and dependency-direction breaks (imports pointing the wrong way, sibling-to-sibling coupling, domain logic reaching into I/O), plus calls between two nodes of the outer tree that never pass through the domain — an acyclic graph pointing downward does not prove the domain was not bypassed.
- **`deep-analyzer`** agent — for the densest/most-central modules, assess interface depth, leaky abstractions, conjoined methods, information leakage, god-objects.

Run authorized finders over disjoint subtrees and deduplicate their full collected results. For machine merging, request a batch object with `scope` and `findings` per `.agents/schemas/finding.schema.json`; use native structured output only if the actual selector supports it, otherwise validate returned JSON explicitly. Agree the severity mapping and retain original role severity and mandatory effort. The parent writes reports. Before the verdict, collect every final result using the available host mechanism; a missing result leaves its subtree unscanned and the dependent verdict UNVERIFIED. Ground every finding in `path:line` — an uncited smell is a guess.

**Loop until dry (unknown-size hunt).** Rot has no known count, so a fixed fan-out misses the tail. For an explicitly deep review, iterate: after each round, aim the next round's finders at the subtrees and smells the previous round did NOT cover (churn list minus scanned, remaining layers), and stop only when **2 consecutive rounds surface nothing new**. Dedup each round against **everything already seen** (including candidates later refuted in Phase 2) — deduping only against confirmed findings makes refuted ones reappear every round and the loop never converges. For an explicitly bounded quick review, a single round over the highest-churn subtrees is acceptable — say so in the report ("coverage: 1 round, top-churn only").

---

## Phase 2 — Rank the opportunities

**Verify before ranking — evidence-gate every ball-of-mud call.** A smell is a guess until proven. Through authorized dispatch, obtain an independent `finding-verifier` result for each Phase-1 candidate (batches of 3–4 in parallel; its 3 lenses: real-today · blast-radius · prior-decisions). **Set verification breadth explicitly**: a quick review uses one independent verifier per finding; findings heading for a **HACK** verdict in a deep review use three independently briefed lenses through authorized dispatch. Collect each final vote; a majority must confirm, ties do not pass, and missing votes leave the panel UNVERIFIED (a HACK label sends someone to restructure code, so it must survive an adversarial panel, not one skeptic's mood). Each candidate must clear the gate: the churn/call-site evidence shows it's real today, `git log -p` on the module shows no logged reason that makes the pattern intentional, and it isn't a **sanctioned exception** — an ADR / decision record, or an INDEX-routed boundary rule whose scope matches that explicitly blesses the seam. A blessed pattern is intent, not mud. Drop REFUTED/STALE findings with a one-line reason — only CONFIRMED findings enter the ranked table, so the user never triages a false positive or a re-litigated decision.

**Name the `ignore-if` before you rank.** A finding whose fix would remove, move or collapse a seam carries one line for the condition under which that shape is deliberate — a wrapper breaking an import cycle, a `switch` that is a factory's dispatch, an unused method that is a test seam — plus the grep that checked it. Asserted without that check it is UNVERIFIED, not CONFIRMED; local findings (duplication inside one file, a long method) need none. And an argument about structure names a direction, not a preference: to call an abstraction speculative, name what it obstructs on the stated horizon, and where the team is still learning the domain a loose shape is correct — what it owes is a recorded consolidation, not a finding.

Label each surviving finding with the shared quality verdict — **SHORTCUT** (bounded debt, schedule it) or **HACK** (violates the architecture, fix before building on top) — as defined by the `quality-auditor` agent. A **SOUND** module is not a finding; it never reaches this table.

**Classify before you rank.** "Painful to change" is a signal, not a complaint: the indicator that a part changed type is that its design can no longer carry current business needs. A CRUD-shaped module accumulating rules and invariants has exactly two readings — the complexity does not move the business, so it is accidental and the *requirement* is the finding; or it does, so this is what the product competes on and the pattern must be upgraded. Say which you took, and name the first only when those rules tie to nothing in `PROJECT.md`/`CONTEXT.md` scope — otherwise it is a Phase 3 question for the user, not an assertion. Changing pattern is normal, and expensive only when the first choice was never made consciously. The component everyone hates and nobody has managed to replace — a reverted rewrite, a dead `v2/`, years of patching — is that second reading at its strongest: characterization tests first, model it in place. Rough code nobody complains about and nobody changes is its mirror, and it leaves the table.

**Name the force, and only from what the repo shows** — change (the churn count), scale, or complexity (essential, or Conway: authorship spread across team directories). "Sloppy" is not a force; time, cost, experience, skill and visibility are organisational facts no scan reaches, so name one only if the user states it and never infer a cause about the people who wrote the code. Then: is the force still acting? If it is, the cleanup re-erodes — either the fix changes the force, or the row is marked **recurring** and the route says so.

Structural debt has three answers and all three are verdict rows: keep it healthy (alternate growth with deliberate consolidation), rebuild it, or **accept it, priced** — chosen out loud, with the price said: the system persists and stops evolving, and the people who can leave, leave. Accepted is a row, never a silent drop.

Score each finding so the user spends effort where it pays off most. **Leverage** (how many callers / how much code gets simpler) against **cost** (how risky/large the change):

| Opportunity | Smell | Verdict | Leverage | Cost | Score |
|-------------|-------|---------|----------|------|-------|
| `path` — <module> | shallow / leaky / misplaced-seam / layer-violation / info-leak | SHORTCUT / HACK | high/med/low | high/med/low | ⭐ rank |

- **Leverage high** = many call sites simplify, a leaked decision gets owned, a hot interface shrinks, or a recurring bug class disappears. **Fan-in alone is not pain**: a module hurts when it is concrete AND widely depended on AND changing often — cross the call-site count with the Phase-1 churn list before scoring. A DB schema or a shared wire format is the archetype; a concrete utility with the same fan-in and no churn is harmless.
- **Traffic** is the third axis, and it ranks: how often the code is touched, not how bad it looks. A mild smell in the hottest file outranks a severe one in a dead corner, and ugly code nobody reads or changes works as an API — leave it. A module with cold history that nothing in the run's scope or the plans backlog points at leaves the ⭐ ranking for a `Parked — no traffic` line with its date and commit count — labelled so the operator can disagree, never a silent drop. A hot module that cannot be cleaned gets isolation proposed, not a rewrite.
- **Cost** = blast radius (callers touched), test coverage present, reversibility.
- Prioritize **high-leverage / low-cost** first; flag **high-cost** ones as "plan via `$prepare`", not quick refactors.
- **One structural finding beats N instances.** When a smell recurs across most of a traced surface — a service layer that only forwards on 9 of the 12 paths traced — file one high-leverage finding stating the fraction with its denominator ("9 of 12 traced", never a percentage of a population you did not enumerate), routed to `$prepare`.

Present the ranked table, and **`Write` it as a durable markdown report** to the **Plans location** from `PROJECT.md` (e.g. `<plans>/<YYYY-MM-DD>-arch-health.md`) so the findings aren't lost when the session ends and you can re-run and compare later (its git policy follows `PROJECT.md` → Artifact git policy). For a visual overview the user can scan, *optionally also* render an HTML version per [REPORT.md](REPORT.md).

---

## Phase 3 — Pick one and grill it

The user chooses an opportunity (via the available user-input tool if it's a real toss-up). Then **`$grill`** through it: what *exactly* is shallow, what the deeper design looks like (apply `$codebase-design` → DESIGN-IT-TWICE.md), what the new seam/interface is, the blast radius, and whether tests exist to make the change safe. Don't restructure on a hunch — resolve the design first.

If the deepening encodes a lasting decision (a new boundary, a chosen seam), record it via `$domain-model` as an ADR so it isn't relitigated.

---

## Phase 4 — Route to the fix

| The chosen change is… | Route |
|-----------------------|-------|
| Small, mechanical, behaviour-preserving, in already-changed/local files | **`$refactor`** (applies + verifies via format/test) |
| Larger, cross-layer, or needs new abstractions/migrations | **`$prepare`** (design + impact + decomposition) → `$implement` |
| Missing test coverage that makes any change risky | **`$test`** first to pin behaviour, then refactor |
| The requirement is the finding, not the module (the accidental reading) | back to the **user** — no code change; the report says what to stop carrying |
| Accepted, priced | stays a row in the durable report with its price written down; re-enters next run |

Hand off the grilled design as the input to that skill. Never apply the restructure here, and never issue a REWRITE verdict: a rewrite is a row in `$prepare`'s alternatives table with its own preconditions, not an outcome ranked here.

---

## Output

```
## Architecture Health — <scope>

### Coverage
- Scope searched, rounds/lenses, full collected results, missing evidence and UNVERIFIED candidates.

### Ranked opportunities
| Opportunity (path) | Smell | Verdict | Leverage | Cost | Rank |

### Recommended next
- ⭐ <top opportunity> — <one-line why it's highest leverage> → route: $refactor | $prepare

### Layer-violation summary
- `path:line` — <violation> (per PROJECT.md dependency direction)

### Deferred / high-cost · Parked
- <opportunity> — <why it needs $prepare, not a quick refactor>
- <opportunity> — parked: last touched <date>, <N> commits/yr, nothing in scope points at it

### Downtime map
- <moving part> — what it does while it is down *(no line = SPOF; `.agents/rules/_generic/resilience.md`)*

### Profile drift
- <PROJECT.md fact> → <reality, with path evidence> — <suggested correction | route: $update-kit>
  *(or "none — profile matches reality")*
```

---

## Hard rules

- **Propose, don't apply.** The fix goes through `$refactor` or `$prepare`→`$implement` — never edit code in this skill.
- **Cite `path:line`** for every finding; phrase it in the `$codebase-design` vocabulary.
- **Evidence-gate every verdict.** No SHORTCUT/HACK call without proof: call-site count, `git log` history, and a check that it isn't a sanctioned exception (ADR / INDEX-routed boundary rule with matching scope). A blessed pattern is intent, not mud — leave it SOUND.
- **Rank by leverage, not by ease.** The point is the highest-impact deepening, not the easiest.
- **Facts from PROJECT.md.** Layers, dependency direction, and "where domain logic lives" come from the profile — don't impose a generic architecture.
- **Don't deepen for its own sake.** A correctly-simple leaf is not a finding (DEEPENING.md → "Not deepening").
- **A health report is not a refactoring campaign.** Large simultaneous restructuring destabilises a system even when every step has tests. Take the top-ranked opportunity; the rest stay rows in the durable report and re-enter on the next run, or when a change lands in that module. Say this when the user asks for all of them at once.

## See also

- **`$codebase-design`** — the vocabulary and the smell/move catalog this scan runs on.
- **`$refactor`** — applies a small deepening + verifies. **`$prepare`** — plans a large one.
- **`$domain-model`** — record a structural decision as an ADR.
- **`$decompose`** — when a finding is service-sized ("this module wants to be its own deployable"), the split/stay decision lives there, not in a refactor.
- **`$revisit`** — when a smell traces back to a *recorded decision* (the sanctioned-exception check hit an ADR you think is stale), test the decision's assumptions there instead of relitigating it here.
- **`$distill`** — hunts *conventional* drift (competing patterns) where this skill hunts *structural* rot; run both periodically.
- **`quality-auditor`** agent — owns the SOUND / SHORTCUT / HACK verdict rubric these labels use.
