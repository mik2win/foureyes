---
name: to-issues
description: "Split a plan, spec or PRD into approved end-to-end local issues with dependencies and an index. Skip finished-epic close-out, execution waves and building a known slice."
---
# To Issues

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

Use the authorized artifact location and git policy. An existing request to create that artifact needs no repeated permission; resolve a missing location before writing. If input names a plan/card/spec, preserve its decisions, checks, deviations and Resume using `../implement/reference/work-log.md`. User questions are Russian; commit/PR text is English; authorship is the user’s or omitted.

Break a plan into **independently-grabbable issues** using **vertical slices** (tracer bullets). Each issue is a thin slice that cuts through *all* integration layers end-to-end — a narrow but COMPLETE path someone can pick up, build, and demo on its own. This is the product-level breakdown that turns a PRD into a backlog of real work items.

The supplied input is the plan/PRD/spec to break down (a file path, or the current conversation).

This skill carries only invariant logic. The backlog location, the local issue-tracker convention, and triage labels come from `.agents/PROJECT.md`; domain vocabulary comes from `CONTEXT.md`.

**Routing check before anything else.** Finished work needing verification/archive → `$close-epic`; a bare progress question → `$epic-status`. Do not create or groom issues as a substitute for close-out.

---

## Phase 0 — Load project facts

Resolve Issues directory, local tracker/naming, Triage labels, Architecture and artifact policy. Read CONTEXT.md and relevant ADRs when present; read the supplied source including every user story. Missing source and thin conversation → ask for scope, do not invent work.

## Phase 1 — Explore for prefactors (optional)

If you haven't already, explore the affected code (bounded search, or authorized bounded read-only exploration for a wide repo) to understand the current state. Look for a **prefactor** that would make the slices easier — *"make the change easy, then make the easy change."* A prefactor becomes the first slice (it blocks the rest), not a hidden assumption inside another slice.

---

## Phase 2 — Draft the vertical slices

Cut the plan into **tracer-bullet** issues:

<vertical-slice-rules>
- Each slice delivers a narrow but **COMPLETE** path through every layer it needs (schema, domain logic, API, UI, tests) — NOT a horizontal slice of one layer ("all the models", "all the UI").
- A completed slice is **demoable or verifiable on its own** — it adds one real, usable increment.
- Any **prefactor** is its own first slice and blocks the slices that depend on it.
- Slices are **independently grabbable**: minimal coupling, explicit `blocked_by` where order matters.
</vertical-slice-rules>

Horizontal slicing is the anti-pattern: splitting by layer produces issues that can't be demoed until the last one lands and that all break together. Slice by *capability*, not by *layer*.

---

## Phase 3 — Quiz the user

Present the proposed breakdown as a numbered list. Per slice show: **Title**, **Blocked by** (which slices must finish first), and **User stories covered** (US-n from the source, if any). Ask:

- Подходит ли **granularity**: крупнее, мельче или как предложено?
- Верно ли указаны **dependencies**?
- Какие slices нужно объединить или разделить?

Iterate (via the available user-input tool, in Russian for concrete forks) until the user approves the breakdown. Don't write files before approval.

---

## Phase 4 — Write the issues (local files)

**Create the authorized issues directory if it does not exist**; this is a direct filesystem write, not a command-dispatcher action. First read existing issue IDs and index; allocate new IDs above the current maximum, detect collisions and never overwrite an existing issue. Interrupted creation resumes from source-story → issue-ID mapping and approved slices, not another allocation of duplicates. Then write one markdown file per approved slice to the **issues directory from `PROJECT.md`** (the local issue tracker), in **dependency order** (blockers first) so `blocked_by` can reference real slice ids. Naming: `<issues-dir>/NNNN-<slug>.md` (zero-padded sequence). Body:

```markdown
---
id: "NNNN"
title: <short capability name>
status: needs-triage   # the entry state — $triage moves it to ready; never stamp ready here
blocked_by: [<quoted ids, or empty>]
user_stories: [US-1, US-3]
---

## Capability
<the narrow end-to-end increment this slice delivers — demoable on its own>

## Layers touched
<schema / domain / API / UI / tests — the complete path this slice cuts, with real paths from
PROJECT.md → Architecture>

## Acceptance
- [ ] <verifiable check that proves the slice works end-to-end>

## Notes
<prefactor needed? patterns to follow? pitfalls? — cite path:line>
```

Preserve existing frontmatter fields and all issue bodies. Merge new rows into the index without dropping unrelated entries, titles, statuses or dependencies. Validate IDs are unique, blockers exist and the dependency graph is acyclic; retain entry status `needs-triage` (or the confirmed project equivalent), never `ready`. Then write/update the index at `<issues-dir>/00-index.md` (this exact name, so `$triage` can find it): the slice list with titles, `status`, `blocked_by`, and the dependency order, so the backlog is scannable.

---

## Output

```
## Issues — <source>

| # | Title | Blocked by | Stories | File |
|---|-------|-----------|---------|------|
| 0001 | <slice> | — | US-1 | <path> |

**Order**: 0001 → 0002, 0003 → 0004
**Wrote**: <N issue files + index> to <issues dir>
**Next**: $triage (sort the backlog) · $prepare <issue> (plan a slice) · $implement <issue>
```

---

## Hard rules

- **Vertical, not horizontal.** Every slice is an end-to-end demoable increment. Reject any "all the X layer" issue.
- **Independently grabbable.** Explicit `blocked_by`; minimal coupling; prefactor first.
- **Local files only.** Issues are markdown in the backlog location — no external tracker calls.
- **Approve before writing.** Phase 3 sign-off precedes any file write.
- **Facts from PROJECT.md.** Issues dir, triage labels, architecture, and naming come from the profile; vocabulary from `CONTEXT.md`.

## See also

- **Before:** `$to-prd` or `$analyst` (the source plan/PRD).
- **`$prepare`** — for an approved slice that's complex, produces the parallel-safe **execution** decomposition (file-ownership waves). `to-issues` = product slices; `$prepare` = how to build one.
- **After:** `$triage` (sort/label the backlog) · `$implement` (build a slice).
