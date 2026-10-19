# <Feature name> — Specification

- **Date:** <YYYY-MM-DD>
- **Ticket / ref:** <ID or —>
- **Status:** Draft

## 1. Context / Problem

**Problem.** <What pain or gap this solves, and for whom it is painful today.>

**Current state.** <How it is handled now: workaround, manual process, or not at all.>

**Value.** <What changes for the user / business if we build this.>

**Stakeholders.**

| Role | Interest / use |
| --- | --- |
| <role> | <how they use or are affected> |

## 2. Requirements

### User stories

- **US-1.** As a <role>, I want <capability>, so that <benefit>.
- **US-2.** ...

### Horizon, scale and trajectory

- **Horizon:** <one-off probe / internal tool / living surface; user-confirmed>
- **Scale:** <users, records, requests today and at three/six/twelve months, with units and dates>
- **Next two plausible features:** <user-owned trajectory>

### Case matrix

> Mark the walking skeleton US. Fill every cell with defined behavior/AC-n or `n/a — <why>`; classify unresolved behavior: research technical facts, ask operator-owned choices, or name an exact empirical gate. Close answerable gaps before handoff.

| US | invalid input | empty/none | boundary/scale | concurrent/repeat | denied role | dependency down |
|----|---------------|------------|----------------|-------------------|-------------|-----------------|
| US-1 (walking skeleton) | <behavior / AC> | | | | | |

### Scope

**In scope**
- <item>

**Out of scope (for now)**
- <item>

### Behavior & rules

> One rule = one observable behavior. A line that needs an "and also" to finish is two rules; split it, or the AC that traces to it can pass while half the behavior is missing.

- <Action> — <effect, validations, side effects, async work>

## 3. Domain model

> Entities/concepts in the project's vocabulary (see PROJECT.md → Domain). Omit if purely technical.

| Entity / concept | Description | Key attributes | Relationships |
| --- | --- | --- | --- |
| <name> | <what it represents> | <attrs, required ones> | <links to other entities> |

**States & transitions** <if the entity has a lifecycle — list states and what triggers each transition; omit if none.>

## 4. Roles / authorization

> Who may do what. Use the roles from PROJECT.md → Stakeholders.

| Action | <role A> | <role B> | <role C> |
| --- | --- | --- | --- |
| view | ✓ | ✓ | |
| create | ✓ | | |

Policy / enforcement: <new vs. extend existing; per project auth rules>.

## 5. Affected areas

> Concrete places in the codebase this touches, grounded in PROJECT.md → Architecture and the codebase-grounding phase. Flag reuse opportunities (DRY).

| Area / layer | What changes | Reuse existing? |
| --- | --- | --- |
| <module / path / slice> | <new / modified> | <existing X / new> |

Data & integration notes: <migrations, backfills, external services, performance hotspots.>

## 6. Assumptions & open questions

**Assumptions** — record confirmed intent, researched facts and named reversible defaults with evidence and limitations. Resolve available code/history/public primary-documentation questions in this phase; do not send technical facts to the operator by default.

| # | Assumption | If wrong → impact | Evidence route | Evidence and limitations |
| --- | --- | --- | --- | --- |
| A1 | <load-bearing claim> | <what breaks / re-scopes> | <user-confirmed / repo-verified / docs-verified / empirical gate> | <confirmed answer; source path/symbol; direct URL + relevant version/date; or exact check, required authority, owner, expected evidence and blocked stage> |

**Open questions** — only retained unresolved decisions or external predicates; explicitly state “No unresolved questions remain” when empty. Preserve settled answers and existing Q IDs. A later empirical/authorization gate is not an observed fact or permission to execute.

| # | Question | Requirement | Owner | Recommendation | Blocked stage |
| --- | --- | --- | --- | --- | --- |
| Q1 | <unresolved decision or exact external predicate> | US-x / AC-n | <named responsible party> | <choice and reason where useful> | <spec / planning / source / execution-activation; exact prerequisite> |

## 7. Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| <risk> | low / med / high | <how to mitigate> |

## 8. Acceptance criteria

> Verifiable, traceable to user stories, and **quantified wherever the thing is measurable** — "fast", "reliable", "handles large inputs" are not criteria until they carry a number and a unit. Put the number in, or list it as an open question; left vague, it is decided silently by whoever writes the code.

- **AC-1 (US-1):** <observable, testable condition>
- **AC-2 (US-2):** ...

**Scenarios** — mandatory for every AC that touches state, money, authorization, or an external contract; elsewhere as needed. The header names the case, never its number.

```
Scenario: Rejects an expired token          (AC-2)
- GIVEN <state>
- WHEN <event>
- THEN <observable result>
```

**Definition of done** — <overall condition for "shipped".>

## 9. Next steps

**Producer exit:** finish available research, required operator answers and ordinary completeness findings before handoff, including same-reviewer correction readbacks. Retain real external blockers with owner, exact check, required authority, expected evidence and blocked stage. Missing independent results remain UNVERIFIED.

| Readiness by stage | Status, evidence and remaining prerequisites |
| --- | --- |
| Specification completeness | <complete / incomplete / UNVERIFIED; coverage and review evidence> |
| Source-entry readiness | <ready / blocked; exact ownership, authorization and prerequisites> |
| Execution/activation admission | <admitted / blocked / not requested; exact authority and predicates> |

1. Run `$prepare <this-file>` for codebase-readiness analysis only after its input gate is satisfied.
2. Implement only with the required source-entry authorization; keep later execution/activation gates separate. Suggested test scope follows the project's testing rules.

End the final response with retained unresolved questions, owner, recommendation where useful and exact blocked stage, or explicitly state none remain.
