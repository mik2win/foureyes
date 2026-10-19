---
description: On-demand Artifact-Continuity Contract — the plan file is the single source of truth; persist decisions, sweep siblings, cross-link reports, validate load-bearing claims, stage gates. Loaded when working with plans/specs/backlog artifacts (the planning skills read it explicitly on entry).
paths:
  - "**/plans/**"
  - "**/backlog/**"
  - "**/_backlog/**"
  - "**/*plan*.md"
  - "**/*spec*.md"
---

# Planning artifacts (generic)

The **Artifact-Continuity Contract**: the planning artifact (plan / spec / backlog doc) is
the single source of truth for the work. Every skill and agent that touches a plan honours
it, so context does not leak between pipeline stages or between sessions. This is the
"Finding Contract" idea applied to plans — one shared invariant, no exceptions.

## Plans are the source of truth — the conversation is not

- A fresh session (or a teammate) reads **only the plan file** — not this conversation. A
  decision that lives only in chat is lost the moment the context resets.
- Anything the next stage or the next session must know goes **into the plan**, not into a
  reply that scrolls away.
- **Executing skills write back to the artifact they were handed.** `/implement`, `/diagnose`,
  `/test`, `/test-spec`, `/refactor`, `/tdd`, `/perf`, `/clean-mvp` and `/sweep` append a dated
  log to the plan/card: changes, deviations with `Decided by`, verification, **re-check later**
  rows with baselines, and unfixed findings. Contract: `skills/implement/reference/work-log.md`.
- Match the length of a written artifact to what the task needs: cover the substance; no
  filler sections, no redundant summaries, no boilerplate. An artifact that must stay current
  is created only once you can name who updates it and on what trigger.
- **You cannot judge the clarity of what you wrote.** Before a plan or handoff is declared
  done, hand the file alone to a context-free reader (a subagent, no other brief): what is
  this, what would you do first? A wrong first guess is the finding. Once per artifact.

## Persist every decision the turn it's made

- The instant a decision is settled — a user choice, a resolved ambiguity, a trade-off,
  scope moved in/out — write it into the affected plan **that same turn**, before moving on.
- **Test scope is a decision.** When test scope is agreed, promote it from a "suggested" note
  to a **required step** with explicit **acceptance criteria** in the plan — not an aside.

## Sweep siblings after any decision or review round

- A decision rarely touches one plan. After it lands, **sweep every sibling plan and the epic
  overview** (ADR / risk register / decision table) for staleness and update what the decision
  invalidated.
- **Verify before claiming "all updated"** — re-open each affected file and confirm; do not
  assert a sweep you did not actually perform.

## Cross-link reports — don't strand them

- A spike / review / grill report written to its own file is invisible to the implementing
  session. From **each affected plan's header**, cross-link every report that bears on it
  (relative path + one-line verdict).
- The epic / overview doc carries a **"Reviews & decisions — READ FIRST"** index listing those
  reports, so the next session opens them before touching code.

## Load-bearing behaviour — verify the claim at its actual evidence level

- Verify load-bearing external service, library, runtime and platform claims using current local evidence and public official documentation or primary sources during preparation. Record direct source links, relevant version/date, supported claims and limitations in the owning artifact. Resolve answerable technical questions now; do not defer them merely because they concern an external system.
- An unresolved claim requiring actual empirical execution, unavailable access, paid/data acquisition or another separately admitted action remains **ASSUMPTION-TO-VALIDATE**. Name its smallest exact check, required authority, owner, expected evidence and blocked stage before anything depends on it. Documentation alone does not establish current host/input/custody behavior or effective permissions. Public research does not authorize operational actions or bypass a denial.

## Stage gates — hand forward only checked artifacts

Each pipeline stage consumes the previous stage's artifact and **trusts it because it was
checked, not because it exists**. The producing skill satisfies its exit gate before routing
onward; the consuming skill re-checks the gate **on entry** and, when it fails, names the
missing items and routes back to the producer (or fixes the artifact with the user first) —
it never silently compensates downstream, where the gap costs more.

| Artifact (producer) | Exit gate — all must hold before the next stage builds on it |
|---------------------|--------------------------------------------------------------|
| Brief (`/discover`) | route recommended · every claim cited (`path:line`) or marked inferred · "searched but absent" recorded · no open question that blocks spec-writing |
| Spec (`/analyst`) | ACs falsifiable with concrete examples and US traceability · unhappy paths per US or explicit n/a · full completeness result collected and answerable gaps closed · assumptions and retained questions identify owner and blocked stage |
| Plan (`/prepare`) | every step WHERE + WHAT + HOW + VERIFY · US→step and AC→step mapping complete · quoted actual interfaces or explicit new contracts · material assumptions user/repo/docs-verified or precisely owned empirical gates · exemplars vetted · waves pass the safety check · Complex tier: completeness before final challenger, full results collected and ordinary findings closed |
| Implementation (`/implement`) | tests green · behavior driven & observed (or skip reason named) · deviation report + log written into the plan · status frontmatter set |

Close answerable research and ordinary completeness/review findings inside the producing phase, including same-reviewer correction readbacks without an arbitrary one-readback or fixed-round cap. After two unsuccessful fixes of the same finding, re-diagnose before continuing within accepted scope/resource bounds. Missing independent results remain UNVERIFIED; self-review does not close them. Preserve settled operator answers; required answers cannot be inferred from silence or elapsed time.

Report artifact/plan completeness, source-entry readiness and later execution/activation admission separately. A future empirical or authorization predicate may remain with exact owner, required authority, expected evidence and blocked stage; it neither authorizes execution nor replaces finishing available planning work. A complete artifact does not unblock a stage whose predicate remains unmet. End the final response with all unresolved questions and their owner, recommendation where useful and blocked stage, or explicitly state none remain.

A gate item that is genuinely inapplicable is **stated** n/a with a reason — never silently
skipped. A returned artifact is not a failure; papering over a weak input is.

The same holds for a whole stage: **a declared skip satisfies the gate, a silent one fails it.**
Skipping an artifact is legal when the downstream artifact names it — what was skipped, why, and
what stands in its place ("no spec: two-line change, the ticket text is the requirement"). An
artifact nobody mentioned is an unchecked input, not an absent need, and the consuming skill
treats it as a failed gate.

## Phase ordering — correctness before structure

When a plan mixes correctness fixes with refactoring, the correctness fixes form the **first,
independent phase** — shippable alone even if every later phase is cancelled. Each structural
phase then carries its own reversibility note. Structure moved before the bug is fixed moves
the bug with it.

## Persistence & new seams

- **Flag git-ignored artifacts.** If a plan/report lands under a git-ignored (local-only)
  path, warn that it won't persist across machines or reach teammates — per the project's
  Artifact git policy (`PROJECT.md`).
- **New seam → design first.** When the work introduces a new module / seam / abstraction,
  run `/codebase-design` **before** planning it — a new abstraction must be justified as a
  deeper module (small interface, more behaviour hidden), not merely more files.
- **New technology → a decision, not a step.** A dependency, datastore, queue or service the
  project does not run yet enters as its own priced line, never through an implementation diff.
- **Two prices per option:** build cost and carrying cost (`docs/decision-craft.md` §13), or unpriced.
