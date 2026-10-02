---
name: to-prd
description: "Synthesize settled discussion or a named source into a traceable PRD with modules and acceptance criteria. Skip a fresh requirements interview and splitting a plan into issues."
---
# To PRD

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

Use the authorized artifact location and git policy. An existing request to create that artifact needs no repeated permission; resolve a missing location before writing. If input names a plan/card/spec, preserve its decisions, checks, deviations and Resume using `../implement/reference/work-log.md`. User questions are Russian; commit/PR text is English; authorship is the user’s or omitted.

Turn what you and the user have **already discussed** into a clean PRD. This is a *synthesis* skill, not an interview — the thinking happened in the conversation (often a `$grill` or `$analyst` session); your job is to capture it precisely. The one thing you do ask about is **which modules the change touches**, because naming the design surface up front is what keeps a PRD from becoming a wish-list that ignores the codebase.

The supplied input may point at a source (a brief/spec path, an issue file) to fold in; otherwise work from the conversation context.

This skill carries only invariant logic. The plans location and naming convention come from `.agents/PROJECT.md`; the domain vocabulary comes from `CONTEXT.md`.

---

## Phase 0 — Load project facts

Resolve Plans location/naming, Architecture/module map, Domain and CONTEXT.md when present. Read any named source fully; write in domain vocabulary.

## Phase 1 — Gather from context (no interview)

Pull the substance from the conversation: the problem, the decisions already made, the scope agreed, constraints, and any open questions raised. Don't re-ask what's already settled — if the conversation answered it, capture it. If the conversation is thin and the PRD would be mostly guesswork, **stop and route to `$analyst`** (the interview skill) instead of inventing requirements.

---

## Phase 2 — The one quiz: modules touched

Before writing, resolve which **modules / layers** this change touches; if not already settled, ask the user (offer your best guess from `PROJECT.md` → Architecture and the conversation, via the available user-input tool, in Russian). Naming the design surface now:

- grounds the PRD in the real codebase,
- surfaces ripple effects and reuse early,
- and flags if the change is bigger than the discussion assumed.

If a touched module is unfamiliar, bounded search to confirm it exists and what it does — cite `path`.

---

## Phase 3 — Write the PRD

Write to the **plans location from `PROJECT.md`** using its naming convention (e.g. `<plans>/<YYYY-MM-DD>-<slug>-prd.md`; prefix a ticket id if the conversation had one). For a longer PRD, an authorized read-only `docs-writer` may return draft text; the parent verifies it and writes the artifact. Never overwrite an existing PRD without a specific update request; preserve settled requirements and source links. Structure:

```markdown
# <Feature> — PRD

- **Date:** <today>   ·   **Status:** Draft   ·   **Source:** <conversation | brief path>

## Problem & value
<the pain/gap, who it's for, why now — from the discussion>

## Goals / non-goals
- **Goals:** <what success looks like>
- **Non-goals:** <explicitly out of scope>

## Requirements
- Numbered user stories (US-1, US-2…) and behaviour, in the domain vocabulary.

## Modules touched
- `<module/layer per PROJECT.md>` — <what changes there> (from Phase 2)

## Constraints & assumptions
<decisions taken as given, deadlines, dependencies>

## Open questions
<unresolved forks that still affect scope or design>

## Acceptance criteria
<verifiable, each traceable to a user story (AC-n → US-n)>
```

Keep it factual and traceable — number user stories, reference them from acceptance criteria.

---

## Phase 4 — Route onward

| Next need | Route |
|-----------|-------|
| Break the PRD into independently-grabbable work items | **`$to-issues <prd-path>`** |
| Codebase-readiness / impact analysis before building | **`$prepare <prd-path>`** |
| Requirements still have real gaps | **`$analyst`** (proper interview) |

State the recommendation and the PRD path.

---

## Hard rules

- **Synthesize, don't interview.** The only question you ask is *modules touched*. Everything else comes from the conversation — if it isn't there, route to `$analyst`, don't invent it.
- **Ground in the codebase.** Modules-touched must reference real paths from `PROJECT.md` → Architecture; confirm unfamiliar ones.
- **Domain vocabulary.** Write in the `CONTEXT.md` language.
- **Facts from PROJECT.md.** Plans location and naming convention come from the profile.

## See also

- **Before:** `$grill` or `$analyst` (where the discussion happens). **`$discover`** brief as a source.
- **After:** `$to-issues` (split into work items) or `$prepare` (plan the build).
