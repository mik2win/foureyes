---
name: triage
description: "Groom local issues with the project state machine, preserve issue bodies and report ready work. Skip creating issues, implementing one and verifying or archiving a finished epic."
---
# Triage

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

Use the authorized artifact location and git policy. An existing request to create that artifact needs no repeated permission; resolve a missing location before writing. If input names a plan/card/spec, preserve its decisions, checks, deviations and Resume using `../implement/reference/work-log.md`. User questions are Russian; commit/PR text is English; authorship is the user’s or omitted.

Walk the local backlog and move each issue to its correct **triage status**, so the board reflects reality and "what's next" has an obvious answer. Triage is a small state machine: an issue carries **one** status at a time and moves forward as it gets clarified, unblocked, or finished.

The supplied input optionally narrows scope — one issue id, or a status to sweep (e.g. `needs-triage`). Empty = triage all open issues.

This skill carries only invariant logic. The issues directory and the **triage labels** (the canonical status vocabulary) come from `.agents/PROJECT.md`.

**Routing check before anything else.** Finished work needing verification/archive → `$close-epic`; a bare progress question → `$epic-status`. Do not create or groom issues as a substitute for close-out.

---

## Phase 0 — Load project facts

Resolve Issues directory and the canonical Triage labels. Read CONTEXT.md when present. Undefined labels → propose `needs-triage → ready → in-progress → done`, plus `blocked`, for user confirmation before any transition.

## Phase 1 — Read the board

List the issues directory and read each issue's frontmatter (`id`, `title`, `status`, `blocked_by`). Unknown status, duplicate ID, malformed frontmatter, missing blocker or dependency cycle → report the exact issue and block that transition; do not treat unresolved blockers as done. Build the current board: count by status, and resolve `blocked_by` — an issue whose blockers are all `done` is *unblocked* and a candidate to advance.

---

## Phase 2 — Triage each issue

**Triage owns the grooming transitions** — getting an issue *ready to be worked*. It does **not** start or finish work: `in-progress` and `done` track *work*, which the user marks as it happens; triage only **reflects** them on the board. Advance only when the entry condition holds:

| From | To | When (triage's job) |
|------|----|----|
| `needs-triage` | `ready` | scope is clear, acceptance is verifiable, no unmet blockers |
| `needs-triage` | `blocked` | depends on an unfinished issue or an external dependency |
| `blocked` | `ready` | its `blocked_by` resolve to verified `done`, acceptance is clear and all external blockers are discharged; removal of a blocker needs evidence, not an empty-list assumption |

**Work states — triage reflects, doesn't drive:** `ready → in-progress` and `in-progress → done` track *work*, not grooming — triage never starts or finishes work itself. Set `in-progress` when an issue is picked up and `done` once its work is verified; the user marks this and triage reconciles it onto the board (and the index) on the next pass. (`$implement` stamps the *plan* file's status, not the issue's — so nothing else advances an issue to these states.) **Route-out (not a status):** an issue that's too big or covers multiple capabilities goes **back to `$to-issues`** to be split — don't force it to `ready`.

When the next status is a genuine judgement call (is this *really* ready? is it one slice or three?), ask the user via the available user-input tool, in Russian — present the issue and the candidate move. Don't silently advance an issue whose acceptance is vague; send it back to `needs-triage` or `$to-issues` instead.

---

## Phase 3 — Apply & report

1. Re-read each issue/index before editing to preserve concurrent/user changes. **Set the `status` frontmatter** on each moved issue (Edit, frontmatter only — never rewrite the body). Update the status column in the index (`<issues-dir>/00-index.md`) if it exists.
2. **Report the board:**

```
## Triage — <scope>

| Status | Count | Issues |
|--------|-------|--------|
| ready  | 3 | 0002, 0004, 0007 |
| blocked| 1 | 0005 (waits on 0004) |
| needs-triage | 2 | 0008, 0009 |

### Moved
- 0004: needs-triage → ready (scope clear, acceptance verifiable)
- 0003: blocked → ready (0001 is done)

### Recommended next
- ⭐ 0002 — <title> (ready, unblocked, highest value) → $prepare 0002 or $implement 0002
```

---

## Hard rules

- **One status at a time.** Each issue carries exactly one triage label; moving forward replaces it.
- **Don't advance on vague acceptance.** No path to "ready" for an issue whose done-condition isn't verifiable — send it back or split it.
- **Frontmatter only.** Triage edits the `status` field, never the issue body.
- **Labels from PROJECT.md.** Use the project's canonical statuses; don't invent ad-hoc ones.
- **Local files only.** Operates on the markdown backlog — no external tracker.

## See also

- **`$to-issues`** — creates the issues this skill sorts (and where an over-large issue gets split).
- **`$prepare` / `$implement`** — pick a `ready` issue and plan/build it; mark the issue `done` once the work is verified (triage reconciles it on the next pass — `$implement` only stamps the plan file).
- **`$epic-status`** — progress over a wave-structured *decomposition* (one epic directory); triage grooms single issues, epic-status reads an epic's waves.
