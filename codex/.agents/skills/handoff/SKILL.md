---
name: handoff
description: "Save current work, decisions, checks and the exact next operation in a durable resume document. Use to pause or checkpoint; skip plan execution and feature specification."
---
# Handoff — snapshot state for resume

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

Use the authorized artifact location and git policy. An existing request to create that artifact needs no repeated permission; resolve a missing location before writing. Preserve the source plan/card/spec as read-only; this workflow does not append an execution log or change its state. User questions are Russian; commit/PR text is English; authorship is the user’s or omitted.

Capture everything a fresh session needs to continue THIS work without re-deriving it. You do NOT implement, refactor, or run heavy builds — you observe the current state and write one resume document. This is the explicit, durable counterpart to the `precompact.sh` hook (an optional activated advisory; it does not replace the saved artifact or prove context reinjection).

This skill carries ONLY invariant workflow logic. Every project-specific fact (commands, plans location, naming convention) is read at runtime from `.agents/PROJECT.md`.

## Phase 0 — Load project facts

Resolve Plans/backlog location/naming, artifact policy and exact test/test:targeted/lint commands for the next session. Read applicable AGENTS compaction guidance. Record missing commands as unconfigured; do not run them.

## Phase 1 — Gather state (no questions, fast, read-only)

Collect from the session and the working tree. Do NOT run the test/lint suite here — a handoff is a snapshot, not a verification (that is `$test` or the opt-in `verify-stop.sh`).

- **Source plan/backlog file** — the supplied input if it names one; else the plan/backlog file this session has been working from; else list candidates and resolve ambiguity before naming a source; modification time alone cannot select the active plan. Note its path (may be none).
- **Git state** — run, from the repo root:
  - `git branch --show-current`
  - If Git or HEAD is absent, record that explicitly, use a timestamp and observed file hashes as the anchor, and omit invalid revision commands.
  - `git rev-parse --short HEAD` — the commit this snapshot describes; it goes into the frontmatter as `git_commit` and is what the next session diffs against to see what moved since (Phase "How to resume" below). Without it, "what's done" has no anchor in time.
  - `git status --short` (modified/untracked files)
  - `git diff --stat HEAD` (size of the change)
  - `git log --oneline -5` (recent commits, for orientation)
- **What's done / what's next** — never a read-back of a session task list (it may not exist, and a ticked item is a claim, not a diff), so this is *derived from evidence*, in this order:
  1. **The source plan's step list** — the authoritative enumeration of the work. Each step is done, in progress, or untouched.
  2. **What the session wrote down** — the plan’s `## Implementation Log` and Deviation rows, plus the named ledger/scratchpad this work used. Read the durable work-log contract for its actual ledger path; do not infer one from a skill name or the prior chat.
  3. **The working tree** — the git state gathered above: `git status --short` and `git diff --stat HEAD` say which files actually moved; `git log --oneline -5` says what already landed.

  **Cross-check the plan against the tree — do not trust either alone.** A clean working-tree diff alone cannot disprove committed work: check the relevant bounded commit evidence and present files. A step with neither current code nor durable verification is unverified, and a file modified with no matching step is either an undeclared deviation or out-of-scope work: say which. Any step whose state you cannot establish from the three sources goes into the doc marked **unverified**, never silently promoted to done — a resume doc that overstates progress costs the next session more than one that admits a gap.
- **Test/lint status** — the *last observed* result from this session (e.g. "tests green before the last edit", "lint not run since"). If unknown, say "not run this session" and record the exact commands so the next session can run them.
- **Key decisions & open questions** — decisions made this session and assumptions or questions still unresolved (mirror the spec/plan's open-questions style).
- **Artifact continuity** (per `rules/_generic/planning-artifacts.md`) — flag any **decision made this session that was NOT yet written into the plan**, and any **sibling plan / epic overview left unswept** after a decision rippled. These are the first things the next session must reconcile; a decision left only in this chat is lost on reset.

## Phase 2 — Write the resume doc

Write a NEW file to the plans/backlog location using the project's naming convention, e.g. `<plans>/<YYYY-MM-DD>-handoff-<slug>.md` (slug from the source plan or the work focus; prefix a ticket id if the project uses one). **Never overwrite** an existing plan or a prior handoff — always a new dated file; use a unique suffix if today’s path already exists.

Frontmatter + sections:

```markdown
---
type: handoff
created: <YYYY-MM-DD>
branch: <current branch>
git_commit: <short SHA of HEAD when this was written>
source_plan: <path or "none">
status: <IN_PROGRESS | BLOCKED | READY_TO_REVIEW>
---

# Handoff — <work focus> (<YYYY-MM-DD>)

## What's done
- <completed step / change, with file refs — plan step ↔ the diff that proves it>
- <step whose state the tree could not confirm> — **unverified**, check `<what to look at>`

## What's next
- <the very next action, then the rest, in order>

## Key decisions
- <decision> — <why>

## Open questions / assumptions
- <unresolved question or assumption to validate>

## Artifact continuity
- Decisions not yet written into the plan: <none | which decisions, into which plan>
- Sibling plans / overview left unswept: <none | which files need reconciling>

## Modified files
- `path` — <what changed / still in progress>

## How to verify
- Branch: `<branch>`; uncommitted: <one-line summary>.
- Run: `<test / test:targeted command from PROJECT.md>`, `<lint command>`.
- Last observed: <e.g. "tests green before final edit; lint not yet run">.

## How to resume
- Checkpoint: <exact step/batch, remaining IDs, pending artifacts and first next operation>.
- Required checks not run: <command/prerequisite or unconfigured>; completed checks: <result, evidence, revision/scope>.
- Re-read this file + the source plan (`<path>`) + `.agents/PROJECT.md`.
- **Re-verify before trusting.** `git log --oneline <git_commit>..HEAD` and `git status --short`
  first: anything there happened after this snapshot. Then take each "What's done" line and
  check it against the live tree — `[from handoff] → [checked now] → present | missing | modified`
  — before building on it. Re-read, then re-check; a line that no longer holds is corrected here,
  not carried forward.
- Retain PARTIAL/BLOCKED progress and decisions; rerun only checks affected by changed inputs or stale evidence. Missing verification commands remain unconfigured, not invented.
- Continue from "What's next"; for execution use `$implement <source plan>`.
```

Keep it factual and short — it is read at the start of the next session, not archived prose. Do not duplicate the full plan; link to it via `source_plan`.

## Phase 3 — Hand off

- Print the resume doc path.
- Summarize in 2–3 lines: where things stand and the single next action.
- Remind the user the next session can pick up with `$implement <source plan>` (or just by reading the resume doc), and preserve the artifact as the resume source; do not rely on a hook, prior chat or native memory.

## Commit (only if handoff docs are shared)

If the artifact git policy in `PROJECT.md` keeps handoff docs **committed**, offer a copy-paste commit block for **this one file** — follow the **Commit Message** pattern in `$implement`: explicit paths only (never `-A` / `.` / a directory), output text the user pastes (**never run it**). If handoff docs are **local** (gitignored), skip this.

## DO NOT

- Do not write code, refactor, or run the full test/lint suite — only snapshot state.
- Do not overwrite an existing plan or handoff file — always write a new dated file.
- Do not run `git commit` or a deploy.
- Do not invent status: if test/lint was not run this session, say so explicitly.

## See also

- **`$implement`** — resume execution from the source plan; writes the deviation report this snapshot complements.
- **`$analyst`** — write a feature spec (not a state snapshot).
- **`$test`** — actually run/verify the suite (handoff only records the *last observed* status).
