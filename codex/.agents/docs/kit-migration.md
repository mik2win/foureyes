# Project-local Claude → Codex migration

Use Python 3.11+ and `tools/migrate-kit.py` from a FourEyes checkout, or the installed `.agents/tools/migrate-kit.py` with an explicit disjoint `--kit-source`. Both providers' migrate skills call this deterministic helper. Scope is an explicit absolute project root with project-local FourEyes and addressed local adaptations. Original `.claude/` and `CLAUDE.md` survive. Unknown artifacts need manual conversion; home setup, memories/chats, credentials and native `/import` are outside this workflow. No hooks, probes or project commands execute during migration.

## Preview and apply

```sh
python3 tools/migrate-kit.py --project /absolute/project --kit-source /absolute/release --plan /absolute/review/plan.json
python3 tools/migrate-kit.py --project /absolute/project --kit-source /absolute/release --apply --plan /absolute/review/plan.json --resolutions /absolute/review/resolutions.json
```

Default is read-only. Preview prints a report and can exclusively create an outside-input `--plan` or `--report` (0600). Apply requires the original plan and regenerates it exactly, including bytes/modes, additions, missing targets, manifest, BASE and release/transformation inputs. Drift returns exit 3 before mutation. Do not edit the plan to dismiss conflicts. `--resolutions` is optional only for a fully resolved plan; apply reads it without replacing it. Reports may use `--report` in every mode with a new outside-input filename. Paths must be absolute, disjoint from project/release and paired Claude source, without symlinks, traversal or private components.

Before the final preview, migration skills use the [text permission conversation](permission-choices.md). To replace policy explicitly, supply an outside-input `--options` JSON containing only the reviewed `permissions` object. The preview binds normalized choices into its fingerprint; apply consumes them from the original plan and does not accept a new options file. Existing config with no replacement stays preserved. An owned managed config replacement is a manual proposal; unmanaged or overlapping settings require addressed reconciliation. The action includes the desired native config in policy metadata. Choices cannot relax private/protected paths, silently enable automation or bypass trust; remote read/write intent is guidance rather than API enforcement. Recovery uses its journal and does not re-interview for permissions.

Each resolution addresses SHA-256 of the action's canonical JSON (sorted keys, indent 2, UTF-8, ensure_ascii=False, trailing newline), and the entire document binds the plan fingerprint. Use [the resolutions schema](../schemas/migration-resolutions.schema.json). Review evidence describes the concrete source/target decision; do not include secret values. An example shape, with hashes replaced by actual reviewed values:

```json
{
  "schema_version": 1,
  "plan_fingerprint": "<plan fingerprint>",
  "actions": {
    "<action SHA-256>": {"action": "keep-target", "evidence": "Existing local policy is retained; source behavior remains manual."}
  }
}
```

| Resolution | Effect |
|---|---|
| `keep-target` | Preserve current bytes or absence; acknowledge that source behavior remains manual/unsupported. Does not take ownership of unknown files. |
| `accept-proposed` | Accept a non-null manual proposal after reviewing the actual source and release file. Conflicts and unsupported entries cannot be accepted this way. |
| `merge` with exact UTF-8 `content` | Addressed manual conversion or reconciliation; mixed AGENTS/INDEX content must preserve all outside prose. Does not manufacture a missing historical BASE. |

Missing helpers, symlinks and duplicate destinations must be corrected before preview; reviews cannot bypass them. All unresolved actions block the whole apply. Settings allow/ask wildcards never become broad permissions. Existing target config, hook registrations, command policy and unrelated skills survive. Fresh policy/hook definitions require addressed review and still require user trust/activation separately; no trust store is written. Format/test/board automation stays OFF unless separately enabled for exact project commands.

Project-local `.claude/commands/` definitions are inventoried and preserved for manual policy review; their shell behavior is never executed or mechanically converted. A present, non-excluded `pr.md` or `mr.md` selects the corresponding native operator-only command skill bundle, while `commit` is always included. Local command adaptations remain visible in the report and do not become native permissions. Existing target command skills retain the usual collision and BASE checks.

## Repeated runs and ownership

The manifest records exact native provider/version/transformation lineage plus original Claude provenance, actual source and transformed BASE blobs under `.agents/.kit-base/`, ownership, exclusions and original preimages. Source adaptations use actual paired Claude BASE and conservative mapping; unfamiliar versions or behavior remain manual. Hash-only or corrupt/missing divergent BASE is a conflict. Reviewed preservation/conversion is reusable only while source and generation fingerprints match; changed inputs require fresh decisions.

Unchanged repeat apply is a no-op without a new transaction. Target-only adaptations remain; source-only changes update from transformed BASE; disjoint both-side edits merge, overlaps conflict. Mixed AGENTS/INDEX blocks preserve outside prose. Manual conversions with changed source require new review. Native update retains migration provenance and uses real BASE, while removal restores only pristine owned content. Review retained project rules and INDEX routing before claiming equivalent behavior.

## Recovery

```sh
python3 tools/migrate-kit.py --project /absolute/project --resume <transaction-id>
python3 tools/migrate-kit.py --project /absolute/project --rollback <transaction-id>
```

These are exclusive journal-based mutation modes and need no live release, plan or broader authorization. Before target writes, `.agents/.kit-backups/<id>/journal.json` records the complete write set and preimages; only touched target preimages enter `files/`. Release staging lives under `.agents/.kit-incoming/<id>/codex/`. BASE persists. Individual file replacements and journal updates are durable; there is no whole-project filesystem atomicity. Manifest advances last.

Exit 0 means resolved preview or successful apply/recovery/no-op; 2 means invalid/unsafe usage; 3 means stale plan or review/recovery conflict; 4 means I/O/interrupted transaction. A failure after preparing the transaction reports its id and recovery boundary. Resume checks all recorded pre/post hashes and modes before changing targets. Rollback journals its own reverse edits and restores only matching transaction writes; later edits conflict and remain. Later outside mixed-block prose can survive guarded rollback. Never restore whole directories. Retained BASE/backups are not temporary templates; cleanup uses the lifecycle helper's owned staging preview.

## Activation handoff

Report installed/changed paths and transaction id, preserved/manual/unsupported behavior, profile facts still missing, and guidance overrides. User reviews `.agents/PROJECT.md`, AGENTS/INDEX routes, project-layer permissions, hooks definitions and project trust through the host. Start a new session and verify the effective profile, discovered skills/roles and desired hook delivery. Installed files and successful parser checks do not prove operational activation. Do not silently chain into bootstrap, native import, publication or broader permissions.
