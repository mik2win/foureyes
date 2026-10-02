---
name: clean-mvp
description: "Remove proven dead code within an authorized source scope, with a findings table, compatibility checks, risky-batch approval and verification. Use for a dead-code sweep; use $refactor for improving survivors, $arch-health for design and $code-review for bugs."
---
# Clean MVP

Input: an optional file/module/source scope; empty means the project source tree, never unrelated documents or configuration. Output: the full proof-of-deadness table, approved removal batches, observed verification, net line change and a durable supplied-artifact log. Display the table before edits; risky, public or unverified-baseline deletions require explicit batch authorization.

## Runtime, scope and artifacts

Use the supplied input as task data, never shell interpolation. Read `.agents/PROJECT.md`; if absent or `profile_status: TEMPLATE`, use applicable `AGENTS.md` facts and state the fallback. Stop only the dependent step when required facts are absent, naming `$bootstrap` as the setup route. Commands must come from the reviewed profile or a safe, reviewed project declaration; no command guessing or execution merely to discover what a script does. Check effective permission and consumer policy before runs or writes. A denied command stops that operation; do not bypass it with another tool.

Before substantive design/review or edits, read `.agents/rules/INDEX.md`, its baseline and matching task/scope rows. Re-read matching rules when scope expands. `paths:` is descriptive routing metadata, not automatic loading. Use actual project code, fixtures, glossary and decisions as evidence; kit examples describe techniques and are never architecture facts about this project. Reuse an existing module/interface before proposing an abstraction; textual duplication alone does not justify a shared generator or another provider framework.

Use only the live host's available tool schemas. Cross-skill invocation is `$name` or an explicit read of the installed `.agents/skills/<name>/SKILL.md` and needed companions; a recommendation does not authorize the next stage. Missing required references stop that stage with the exact path; do not borrow another provider's copy. Ask user questions in Russian, preserving code identifiers and paths.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Verify actual selector/discovery and result collection; without a selector supply the full decoded role instructions and disclose host fallback. A task label selects no role. Inherit session model/reasoning; no automatic fork, separate filesystem or project-memory store is assumed. Read-only delegates return full reports to the parent, which persists them and makes decisions. Collect and validate every required final result before a verdict; notification, timeout or finished status is not a report. Optional analysis may run inline with loss of fresh review stated; independent verification gates remain UNVERIFIED without an independent result.

Honor exact authorized scope and existing consumer policy, including test restrictions. Reports, `CONTEXT.md`, `CONTEXT-MAP.md`, ADRs, decisions and project conventions are project-owned durable artifacts, excluded from kit update/teardown ownership. Resolve their paths and git policy from the project, preserve existing content, and confirm a new destination when none is authorized. Do not add empty document scaffolds. Never stage, commit, push, merge, deploy or publish; operator commands may be suggested as text. Commit/PR text stays English with no tool/model byline. Never access `.env*`, secrets, credentials, private keys/PEM or native auth/memory/chat/transcript stores without explicit target-specific authorization; exclude them from all searches and history-content reads and do not display values.

When a plan/card/spec was supplied, read its current scope, decisions and latest result before continuing. Keep progress, evidence, deviations and the first unfinished step in that artifact; append the full result before the final reply using [the work-log contract](../implement/reference/work-log.md). Resume from persisted state, rechecking changed inputs and preserving unchanged completed checks. The plan/card log is an additional authorized output alongside the skill-specific artifact below. Each missing observation stays UNVERIFIED with a concrete next check; chat is a copy of the durable result.

Within an authorized MVP source scope, code proven unreachable may be removed after its evidence and decision gate. First check the project's compatibility promise and sanctioned decisions: a shim or exported surface can still be live for external consumers. Git history is recovery evidence, not deletion authorization. Preserve unrelated files, user-owned artifacts, fresh work and uncommitted changes. This skill SWEEPS and APPLIES deletions; it does not redesign what stays (`$refactor`) and does not judge architecture (`$arch-health`).

The supplied input optionally scopes the sweep to a file, directory, or module; empty = the whole source tree per `PROJECT.md` → Architecture.

---

## Phase 0 — Load profile

1. Read `.agents/PROJECT.md` — **Commands** (`test`, `lint`, `format`), **Architecture** (source layout, layers, entry points), and **Conventions notes**. If missing or still `TEMPLATE`, fall back to the root `AGENTS.md` (read explicitly when needed) when it carries the commands/architecture — note you're running without a kit profile; only if *neither* has them, **STOP** and tell the user to run `$bootstrap` first.
2. Read INDEX-routed rules matching the sweep scope; re-read on scope expansion. They define module exports, registries, compatibility and intentional extension points. Check relevant ADRs too; never assume a stack or remove a sanctioned seam.
3. If `CONTEXT.md` exists, read it so findings are named in the project's vocabulary.

---

## Phase 1 — Sweep categories

Scan the scope for each category. Grep-driven; read a file in full before judging its symbols.

1. **Unused imports/symbols** — inspect the reviewed `lint` command from PROJECT.md; run it only if it detects unused imports without fixing files or writing unapproved outputs; otherwise grep per symbol.
2. **Dead functions/classes/types** — definitions with zero live call sites, including internal callers; absence of external callers alone is not deadness. A test-only caller means: check whether the tested behavior still matters; if not, both go.
3. **Back-compat shims & legacy wrappers** — `deprecated`/`legacy`/`compat` markers, old-name aliases, thin wrappers that only forward to a newer unit, re-exports kept "for compatibility", deprecation-warning calls, `_old`/`_legacy` names.
4. **Stale TODO/FIXME/HACK/XXX/TEMP** — done → delete the comment; actionable now → record a follow-up at the authorized backlog location; the hack itself removable → remove code + comment.
5. **Commented-out code** — delete; git history is the archive.
6. **YAGNI abstractions** — single-use helpers → inline; single-implementation interfaces → concrete (unless a documented extension point per the rules/ADRs); never-varied config options → hardcode; feature flags pinned to one value → remove flag + dead branch.
7. **Unreachable code** — statements after return/throw/break, branches that can never run, handlers for errors the guarded block cannot produce.
8. **Empty & pass-through files** — value-free re-export files (per the stack's module-export idiom in the installed rules), empty modules, 100%-delegating wrappers, empty test files.

**Loop until dry.** Dead code has no known count, and each deletion can orphan more code (the sole caller of X was itself dead). So the sweep iterates: after applying a batch (Phase 5), re-run the categories over the affected areas — freshly orphaned symbols are new findings. Stop when **2 consecutive passes surface nothing new**. Dedup each pass against everything already **seen** (including findings refuted by the Proof-of-Deadness gate or by the user) — not just against deleted items, or refuted candidates re-surface every pass and the loop never converges. Persist the seen-set as `symbol@file`, batch fingerprints, pre-images and next pass in the active artifact or authorized report; scratch storage is a cache, not the only resume record.

---

## Phase 2 — Proof of Deadness

Nothing counts as dead until **ALL** of these pass. Record the evidence per finding:

- [ ] **Zero references**: grep the symbol/file name across the whole source tree — no call sites, imports, or mentions outside the definition itself.
- [ ] **Not an entry point**: not registered as a CLI command, route, job, handler, or plugin per the entry points named in PROJECT.md → Architecture.
- [ ] **Not dynamically referenced**: grep for the name as a *string* — reflection/dynamic dispatch, DI-container or registry keys, config/serialized-data keys, template references.
- [ ] **Not exported surface**: not part of the module's public export per the stack's export idiom (installed rules) with plausible external consumers.
- [ ] **Not fresh WIP**: `git log --oneline -10 -- <file>` shows no recent work suggesting the code is mid-flight rather than abandoned.

Any box unchecked → the finding is at best **Medium/High risk** and must pass the Decision Gate; if evidence is genuinely ambiguous, keep it and note why.

---

## Phase 3 — Findings table (before ANY deletion)

Present the full table BEFORE editing anything — evidence first, deletions second:

| # | Category | File:Line | What | Evidence (proof summary) | Action | Risk |
|---|----------|-----------|------|--------------------------|--------|------|

Risk levels:
- **Low** — zero references anywhere, all proof boxes checked → may proceed after the table.
- **Medium** — referenced only by tests, or indirectly via string/dispatch patterns.
- **High** — user-visible (command, endpoint, documented behavior), exported surface, or plausibly referenced dynamically/by config.

## Phase 4 — Decision Gate

For every **Medium/High** finding, confirm via the available user-input tool **before** deleting — **batched** (one Russian question per group of related findings, options like «Удалить группу / Сохранить группу / Разобрать по одному»), never one prompt per item. Existing authorization for the exact reviewed batch remains valid. Low-risk findings may proceed after the Phase-3 table only within explicit cleanup ownership and with all proof boxes, compatibility checks and a verified baseline; invocation alone never authorizes unrelated deletion. Never auto-delete anything user-visible.

## Phase 5 — Apply & verify

1. Apply approved deletions with Edit (whole files: remove through an available authorized file operation), smallest safe batches first.
2. Run the `format` command from PROJECT.md (skip and note if `n/a`).
3. Run the reviewed `test` command from PROJECT.md. Capture the pre-deletion baseline first. A new regression stops the sweep: restore only this batch's edits, preserving pre-existing user changes, mark the finding refuted, and investigate before continuing. Never use git reset/checkout to discard unrelated work.
4. **No test command (`n/a`) or unverifiable baseline**: say so explicitly — nothing pins behavior, so EVERY batch (including Low-risk) needs the user's explicit go-ahead via the Decision Gate, and recommend `$test` to add coverage first.
5. Sanity check: the diff should be **net-negative** lines; a sweep that grows the codebase went wrong.

## Persist to the artifact

*(Mandatory when the supplied input or the session brief names a plan, card or spec file.)* Follow [`../implement/reference/work-log.md`](../implement/reference/work-log.md). Keep a ledger on disk from the first phase and record deviations the moment they are decided. Before the final reply, append `## Clean-MVP Log — <date> — <verdict>` to that file; its `### Result` is the Phase-3 findings table (each row's action and proof of deadness) and the net line change. Anything you could not observe yourself goes under `Re-check later`, with its command and today's baseline: a post-deploy log grep, a soak count, a UI gesture. The chat output is a copy of the log, never the only record. No planning artifact → skip this section.

Finish with a copy-paste commit suggestion for the touched files, **plus the plan/card file the log was appended to** — explicit paths only (never `-A`, `.`, or a directory; a path stages its deletion too). Never run `git add`/`commit`/`push` yourself; the user runs it.

---

## Hard rules

- **Evidence before edits.** The Phase-3 table with per-item Proof-of-Deadness comes BEFORE any deletion; an unproven finding is a guess, not a candidate.
- **Gate the risky ones.** Medium/High findings require authorization for the reviewed batch through the available user-input tool — never one-by-one spam, never silent deletion of user-visible or exported surface.
- **Verify, never publish.** Run `format` + `test` from PROJECT.md after applying; never `git add`/`commit` — suggest the command as text.
- **Facts from PROJECT.md.** Commands, layout, entry points, and idioms come from the profile and installed rules — never assume a stack.
- **Delete, don't improve.** Restructuring survivors is `$refactor`'s job; this skill only removes what's dead.

## See also

- **`$refactor`** — cleans and improves the current diff (includes small-scale dead-code removal within changed files); this skill sweeps the whole tree and only deletes.
- **`$arch-health`** — ranks architecture-level rot (shallow modules, layer violations) and proposes; run it when the problem is design, not cruft.
- **`$code-review`** — hunts correctness/security bugs in a diff; this skill never judges correctness of what remains.
