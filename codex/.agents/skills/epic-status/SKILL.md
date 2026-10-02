---
name: epic-status
description: "Report an epic’s evidence, partial work, blockers, ownership collisions and next safe wave without edits or launches. Skip verification and archive close-out, issue grooming and session snapshots."
---
# Epic Status

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

This skill writes no artifact, plan log or status. Report observed decisions/checks without mutating their source. User questions are Russian; proposed commit/PR text is English; authorship is the user’s or omitted.

A **strictly read-only** dashboard over one epic — a `<backlog>/<task-name>/` directory produced by `$prepare` Phase 6 (see `skills/prepare/reference/parallel-wave-execution.md` for the wave model this skill reads). It answers: where does the epic stand, which wave is current, what is the **next safe wave**, and do any running sessions **collide on ownership**. It changes nothing: statuses are stamped by `$implement` and reconciled by the user; this skill only reports and recommends.

This skill carries only invariant logic. The backlog location and commands come from `.agents/PROJECT.md`. `Bash` is for read-only inspection (`git log`, `git status`, `ls`) — never mutation.

**Mechanical board evidence:** use the exact reviewed `board:status` command from Commands, if available and authorized. Quote its output and compare it with the actual board. Missing/failing tool → state skipped/failed and read the artifacts manually; never claim a clean validator. Do not invent `epic:status` or a helper path.

## Phase 0 — Load project facts

Resolve Plans/backlog and Archive location. Resolve the named epic inside that scope; empty input → list candidate overview directories and ask which one. Look for a parent RUN-ORDER.md only up to the authorized program root; when found use it for ordering and reconcile it against plans, otherwise proceed without creating one.

## Phase 1 — Gather evidence (read everything, assume nothing)

Status comes **only from what is on disk** — never from memory of past sessions. Checklist:

- [ ] `00-overview.md` — summary, subtask table, dependency graph, **wave schedule**, and **file-ownership matrix** (Owns / Reads / Shared edits per task).
- [ ] Every `NN-<subtask>.md` — the header line (`Wave` · `Owns` · `Reads` · `Deps` · `Shared edits` · `Solo`), the `status` frontmatter if `$implement` stamped one (`DONE | PARTIAL | BLOCKED`, `completed_at`, `notes`), and any appended `## Implementation Log` sections.
- [ ] The archive location — locate moved plans and read their terminal evidence; archive placement alone is not done.
- [ ] `implementation-prompts.md` — the per-session `$implement` briefs, grouped by wave.
- [ ] The parent `RUN-ORDER.md`, **if Phase 0 found one** — this epic's row(s): Mode, Model, `∥` marks, `Owns`, the Status cell, any inline cross-row collision note, and the Follow-ups section. Status cells carry what the plans do not: commit SHAs, E2E counts, measured deltas, re-pricings, and what spun out.
- [ ] `git status --short` and `git log --oneline -15 -- <owned files>` — uncommitted or recent activity on a subtask's `Owns` files signals an in-progress or freshly merged session.

Derive each subtask's status from this evidence, cited as `path:line`:

| Evidence | Status |
|----------|--------|
| Verified `status: DONE` with durable evidence | **done** |
| `status: PARTIAL` | **partial — incomplete**, retain remaining steps and checks |
| Archived file without terminal verification | **unknown**, archive placement alone proves no completion |
| Frontmatter `status: BLOCKED` | **blocked** — quote the `notes` |
| Implementation Log present but no final status, or uncommitted working-tree changes on its `Owns` files | **in-progress** |
| None of the above | **not started** |

If the evidence conflicts (e.g. log says done, no status stamped), report the drift verbatim and propose the exact fix — **do not apply it**.

## Phase 2 — Wave math

1. **Current wave** — the earliest wave in the schedule with any subtask not yet verified done (including PARTIAL).
2. **Deps landed?** — per pending subtask, every `Deps` entry must be verified DONE and its owned changes reachable on the named local integration branch. A commit on another branch is not merged evidence; an unknown integration target or uncommitted done-work does not count as landed. Do not fetch or access a remote to fill the gap.
3. **Next safe wave** — the earliest wave whose subtasks are all not-started, all Deps landed, and — **re-verified from the `Owns` declarations, not trusted from the schedule** — pairwise-disjoint on `Owns` with ≤1 editor per `Shared edits` file. Honor `(solo)` waves: a solo subtask runs alone, never alongside siblings.
4. **Collision check** — for everything currently **in-progress** (plus anything you're about to recommend): verify all `Owns` sets are pairwise disjoint and no shared file has two editors. Two in-progress subtasks sharing an `Owns` file is a **COLLISION — flag it loudly**, name both subtasks and the file, and recommend pausing one. Never recommend a launch into a collision.
5. **RUN-ORDER reconciliation** (only when Phase 0 found one). The RUN-ORDER is the execution truth; plan frontmatter is what the sessions actually stamped. Report the **drift between them**, each side cited:
   - a row marked done whose plan carries no terminal status, or the reverse;
   - a row whose Mode/Model/wave position the plans contradict;
   - a Follow-ups row with no card file behind it, or a card with no row.

   Propose the exact edit for each drift item — **never apply it**, and never write into `RUN-ORDER.md`: it is a serialization point with exactly one writer.
6. **What can launch in parallel right now.** Answer from the RUN-ORDER's `∥` marks **and** the `Owns` sets when a RUN-ORDER exists — not from the dependency DAG alone; the `∥` marks encode cross-card facts the DAG cannot see, and inline notes ("F2.7 and F2.8 both edit `<file>` — run them in order") override a `∥` mark. Re-verify disjointness yourself before recommending; a `∥` mark that the current `Owns` sets contradict is drift, and drift loses to evidence.

## Phase 3 — Report (fixed contract)

```
## Epic: <task-name> — <N> subtasks · <done> done · <partial> partial · <in-progress> in-progress · <blocked> blocked · <unknown> unknown · <left> not started

| Wave | Subtask | Status | Owns | Deps met? |
|------|---------|--------|------|-----------|
| W1   | 01 — <name> | done (00-overview.md:12, 01-<name>.md:3) | <files> | — |
| W2   | 03 — <name> | in-progress (git: uncommitted) | <files> | yes (01 merged) |

### Current wave: W<k> — <what's still open in it>
### Collision check: OK — in-progress Owns pairwise disjoint
   (or) ⚠️ **COLLISION**: 03 and 04 both own `<file>` (03-<name>.md:2 · 04-<name>.md:2) — pause one.
### Next safe wave: W<k+1> — SAFE / NOT SAFE (<unmet dep / collision / blocked upstream>)
Launch when ready (briefs in implementation-prompts.md, "Wave W<k+1>" section):
- Session 05: $implement <backlog>/<task>/05-<name>.md   (solo: no · owns <files>)
### Blockers / drift
- 06 BLOCKED — <notes> (06-<name>.md:4)
- Drift: 02 has a log but no terminal evidence — propose reconciliation; do not suggest DONE from a log alone.
```

**Only when a parent RUN-ORDER exists**, add these two sections — omit them entirely otherwise (no "no RUN-ORDER found" line):

```
### RUN-ORDER: <path> — rows for this epic
| # | Row | Mode | Model | ∥ | RUN-ORDER says | Plans say |
|---|-----|------|-------|---|----------------|-----------|
| 2.3 | 05-<name> | I | default | ∥ | done (RUN-ORDER.md:41) | no status stamp (05-<name>.md:2) — **drift** |
### Parallel-safe right now: 05 ∥ 07  (∥ marks + Owns re-verified disjoint)
   (or) 05 only — 07's ∥ mark contradicts its Owns (`<file>` shared with 05); RUN-ORDER row is stale.
```

Every claim in the report must be citable to a file and line (or a git command's output).

## Hard rules

- **Strictly read-only.** Never edit a `status` field, never write or archive files, never run `git add`/`commit`, never launch sessions. You *recommend*; the user launches and `$triage`/ `$implement` own the state changes. **A RUN-ORDER is never written or created here** — drift is reported with the exact proposed edit; the operator applies it.
- **Evidence only.** Every status comes from frontmatter, logs, `00-overview.md`, or git output on disk — never from conversational memory. Unknown is reported as unknown.
- **Collisions are loud.** A shared `Owns` file between in-progress subtasks is a headline finding, not a footnote — and disqualifies any wave recommendation that worsens it.
- **Re-verify, don't trust.** The next-wave verdict is recomputed from the `Owns`/`Deps` declarations, not read off the wave schedule table — or off a RUN-ORDER `∥` mark, which is a claim about ownership, not proof of it.
- **Facts from PROJECT.md.** Backlog and archive locations come from the profile — never hardcoded.

## See also

- **`$prepare`** — creates the wave-structured decomposition this skill reads (and its `reference/parallel-wave-execution.md`, the canonical layout).
- **`$implement`** — runs one subtask session; stamps `status` and appends the Implementation Log.
- **`$triage`** — grooming of single backlog issues (not epics).
- **`$handoff`** — snapshot of one session's live state (not the whole epic).
- **`$close-epic`** — the terminal counterpart. Escalate here only when the ask is to *verify and archive*; "is the epic done?" is answered by this skill.
