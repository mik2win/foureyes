---
name: migrate
description: "Migrate an existing project-local FourEyes Claude adaptation into Codex with deterministic preview, preserved target edits, reviewed apply and journal recovery. TRIGGER: move this Claude kit to Codex or resume/rollback its migration. DO NOT TRIGGER: fresh native install (bootstrap), same-provider update (update-kit), cleanup/removal (teardown), or home/native import."
allowed-tools: Read, Grep, Glob, Bash, Write, AskUserQuestion
disable-model-invocation: true
effort: medium
---
# Migrate a project-local FourEyes installation

Read `.claude/PROJECT.md` when present; missing or TEMPLATE profile falls back to root CLAUDE facts. Migration inventory can run without a filled profile. Read CONTEXT.md only for project terms; do not guess stack commands.

The closest neighbor is /update-kit: it reconciles one provider's installed kit; /migrate converts a project-local Claude adaptation into Codex while retaining both providers. Input is the explicit project scope and release, plus optional reviewed plan or transaction id. With no scope, ask in Russian for the target project before dependent work. Do not infer a home installation. Output a deterministic plan or transaction, installed/preserved/manual/unsupported paths, and activation handoff.

## Scope → preview → apply

Find the actual FourEyes checkout's `tools/migrate-kit.py`, or installed `.agents/tools/migrate-kit.py` with an explicit release. If unavailable, stop with the missing helper and request its location in Russian; do not implement migration by copying files. Read the selected release's migration contract (`codex/.agents/docs/kit-migration.md` from a checkout; `.agents/docs/kit-migration.md` when installed) before mutation. Skip unrelated lifecycle/pack references unless a concrete decision needs them.

1. Bind an absolute project root, supported claude→codex pair and disjoint explicit release. The tool's default is a read-only preview. Use a new outside-input plan path, inspect every decision and actual addressed source/release content, and preserve original Claude files and existing target policy.
   Before the final preview, read the selected Codex release's `.agents/docs/permission-choices.md`. Ask in ordinary Russian text for desired workspace/path access, network/domains, remote read/write intent and additional constraints; receive a free-text answer rather than an AskUserQuestion form. Propose retaining existing target policy or fresh defaults, wait for the answer unless already supplied for this operation, and carry unspecified current restrictions forward. Explicit replacements enter preview `--options`; apply uses the choices bound into that plan. Inventory can continue while waiting, but permissions cannot change. A domain allowlist is not read-only API enforcement.
2. Resolve manual/conflict actions through the documented outside-input resolutions JSON bound to the current plan and action hashes. Show the concrete proposed writes and preservation outcomes. Continue apply when the user's task already authorizes that reviewed scope; ask in Russian only for a missing substantive decision or authorization. Unsupported behavior stays manual; null output is never a proposed write. Missing helpers and unsafe paths need correction, not a waived check.
3. Invoke `--apply --plan <reviewed-plan>` with `--resolutions` only as needed. A stale plan stops with exit 3: regenerate a preview and review changed inputs before any retry. Never rebuild and apply silently. Do not install only the resolved subset.

## Recovery and repeated runs

For an interrupted transaction, use its returned id and durable journal. `--resume <id>` and `--rollback <id>` are separate mutation modes with explicit project, using retained state without a live release or native memory. Resume validates pre/post fingerprints; rollback preserves later user edits and reports conflict. Stop on a recovery conflict and reconcile the addressed paths. Preserve BASE, preimages and source provenance; cleanup is a separate owned staging preview.

Repeated migrations use the same preview/apply interface: unchanged is no-op, source-only/target-only changes reconcile from actual BASE, and overlaps or missing BASE require review. Keep unknown project-owned artifacts. Do not infer permission to delete source files, restore directories, transfer settings wholesale or widen permissions.

## Activation handoff and hard rules

Report applied/unchanged/recovery status separately from operational activation: changed/installed paths, preserved manual/unsupported source behavior, transaction/recovery boundary, missing facts and guidance overrides. User reviews project trust, effective project-layer permissions and hooks definitions; a new session verifies profile loading, skill/role discovery and desired hook delivery. No native activation claim follows from successful file writes.

Only project-local non-secret runtime inputs are in scope. No home setup, auth/secrets, sessions/memory, trust-store changes, native `/import` from an ongoing task, project command/hook execution, staging/commit, deploy or publication. The wrapper grants no broader permissions. End after the authorized migration and handoff.

## See also

/bootstrap for a fresh native installation; /update-kit for same-provider reconciliation; /teardown for owned cleanup/removal; /which-skill for routing.
