# Project-local kit lifecycle

The maintained CLI is `tools/kit-lifecycle.py`; the release copy installs at `.agents/tools/kit-lifecycle.py` together with `kit_lifecycle/`. Python 3.11+ stdlib is required. It performs no Git mutation, project command, network call, home configuration or trust write. Skills bootstrap, update-kit and teardown use this engine. Installed lint/hook helpers and recovery work without the source checkout; a new installation/update requires an explicit Codex release.

## Commands and review

```sh
python3.11 /release/codex/.agents/tools/kit-lifecycle.py bootstrap --project /project --kit-source /release/codex --options /review/options.json --plan /review/install.json
python3.11 /release/codex/.agents/tools/kit-lifecycle.py bootstrap --project /project --kit-source /release/codex --options /review/options.json --plan /review/install.json --apply
python3.11 .agents/tools/kit-lifecycle.py update --project /project --kit-source /new-release/codex --options /review/options.json --plan /review/update.json
python3.11 .agents/tools/kit-lifecycle.py update --project /project --kit-source /new-release/codex --options /review/options.json --plan /review/update.json --apply
python3.11 .agents/tools/kit-lifecycle.py cleanup --project /project --transaction <id> --plan /review/cleanup.json
python3.11 .agents/tools/kit-lifecycle.py rollback --project /project --transaction <id> --plan /review/rollback.json
python3.11 .agents/tools/kit-lifecycle.py teardown --project /project --plan /review/remove.json
python3.11 .agents/tools/kit-lifecycle.py resume --project /project --transaction <id> --apply
```

Dry-run is default and writes nothing in the target. Options and plan are explicit files outside the project. Add --apply to the identical reviewed cleanup/rollback/teardown command after its concrete preview is authorized. Apply regenerates the plan from current source/target/state and refuses stale or altered plans before writing. Resume uses the retained journal and checks each file's before/after bytes and mode. Exit 0 means success/no-op, 2 means preview conflicts, 3 means invalid input, stale plan or recovery conflict. Stop dependent work on any nonzero result.

Use an existing absolute, non-symlink project root and a disjoint release directory. A checkout selects its codex child only by the complete release signature; ambiguity requires an explicit provider payload. Never bulk-copy a repository or overwrite .agents/.codex. Protected/private paths, symlinks and multiply linked files are refused; probes exclude dependency/build/cache/private/provider state trees and read only bounded permitted text. Database/connection configuration is existence-only. All probes are declarative; inspect is PENDING, not executable code.

## Options

Initial options may contain a complete reviewed `profile` string, `git_host` (github/gitlab/none), `board` (helper installation only), `local_artifacts` (accepted .gitignore lines), `exclude` (exact installed paths), `resolutions`, `packs` and reviewed `permissions`. No options means generic-only, TEMPLATE profile, commit skill and automation OFF. This does not mark missing project facts as ACTIVE. Existing profiles remain project-owned and upstream never replaces them. For an explicit fact correction, `profile_sections` maps an exact heading to `{before_hash, text}`: hash the current complete `## Heading` section through the next heading; text must preserve that heading. Unrelated sections are untouched.

Setup skills first use the [text permission conversation](permission-choices.md): propose current policy or fresh defaults, receive a free-text answer and convert accepted choices into optional `permissions`. The object selects workspace read/write, literal project-relative path overrides, command network off/allowlist/unrestricted, host allow/deny rules, intended remote read/write and additional project guidance. Network-on rendering enables the proxy; remote read/write intent is guidance and requires service-side controls for actual enforcement. Normalized choices persist in manifest options and survive update without a replacement. Existing local edits and namespace overlaps still require reconciliation; no permission choice silently resets policy, trusts hooks or authorizes operator actions.

Pack selection is explicit; dry-run reports candidate detect evidence. Each selected pack needs decisions for entry guidance, affected assumptions, selected rules and, when Ruby/Rails/PostgreSQL overlap, composition. First preview with `selected: true` to obtain each required review_hash. Then supply accepted evidence/revision/action and actual scopes; preview again to obtain any further reviews exposed by resolved prerequisites. All selected pending or stale reviews block apply. Each decision uses this shape:

```json
{
  "packs": {
    "python": {
      "selected": true,
      "decisions": {
        "entry": {"accepted": true, "review_hash": "<preview token>", "revision": "1", "evidence": "Reviewed project policy and entry boundaries", "action": "adopt"},
        "assumption:layering": {"accepted": true, "review_hash": "<preview token>", "revision": "1", "evidence": "Reviewed current source structure", "action": "adopt"},
        "rule:python-design.md": {"accepted": true, "review_hash": "<preview token>", "revision": "1", "evidence": "Actual core roots", "action": "adopt", "scopes": ["src/core/**/*.py"]}
      }
    }
  }
}
```

Use adopt/relax/skip; relax needs a reviewed replacement string changing actual convention text, plus scopes. Pack entry relaxation supplies accepted guidance, retaining action/test/command boundaries. Decision tokens bind metadata, source bytes, probe result and a bounded source-evidence revision; changed evidence re-proposes decisions. Retain previous accepted decisions on unchanged inputs. A pack-wide assumption gates all pack artifacts. An ABSENT conditional with on_absent=skip installs nothing; ask/UNKNOWN/PENDING needs review. Skip never installs the affected rule. Composition evidence must explain policy resolution; contradictory rows must be relaxed or skipped individually. Use addressed scopes in both rule paths metadata and INDEX. Existing scopes are retained unless the reviewed rule decision explicitly sets rescope=true.

`templates` inside a selected pack maps context template filenames to complete reviewed project facts. Existing context remains project-owned; missing facts produce no context row. Rules retain pack-specific directories; skills retain namespaced identities and whole bundles. Pack AGENTS is a build-time entry, never root/nested runtime guidance. Accepted behavioral paragraphs and selected rows enter the managed INDEX block; project rows outside it survive.

An addressed ordinary kit-file conflict may use `resolutions[path]` with accepted=true, evidence, before_hash of current bytes (null for absence), source_hash of pristine incoming bytes and action=keep-mine/take-new/merge. Merge also supplies the exact reviewed content string. These are explicit manual decisions bound to both sides; they never infer content from a missing BASE. The new BASE remains pristine THEIRS. Mixed-section conflicts and project facts use their own scoped review and cannot be replaced through this whole-file resolution surface.

## Ownership and content

Manifest v2 at `.agents/.kit-manifest.json` records version/provider/digest, exact installed paths, original pack/source-name, transform version, kit-owned/project-owned/mixed/intentionally-excluded ownership, observed modes/hashes, decisions and exclusions. Its [schema](../schemas/kit-manifest.schema.json) describes persisted state. Accessible `.agents/.kit-base/<sha256>` blobs retain source bytes, transformed pristine BASE and original mixed content. Hashes classify changes; content merging reads and verifies bytes. Missing/corrupt/hash-only BASE forces manual reconciliation whenever bytes are needed. Adapted MINE is never promoted to pristine upstream BASE.

Updates keep local-only changes and converged results, accept upstream-only changes and merge disjoint text edits from BASE. Overlapping edits are explicit conflicts. Rules preserve local paths and matching INDEX scopes. Unmanifested destinations conflict even when identical; identical content alone is not ownership. Removed/deselected pristine kit files can be removed; locally modified files conflict. Excluded paths are never re-added. Project profile/context, ADRs, backlog and unmanifested skills/settings are not upstream replacement targets.

Managed AGENTS/INDEX/.gitignore/TOML blocks preserve outside content. Existing unowned blocks or overlapping config keys conflict before writes. Existing hook JSON objects merge disjoint keys and append distinct entries; ambiguous values conflict. Hooks/config presence does not prove activation; review overrides, trust, effective profile/rules and hook definitions in the runtime. Never import home provider/auth/notify/telemetry configuration or modify trust storage.

## Transactions and removal

Before target edits the helper stores touched preimages and modes, created-path/directory ledger and journal at `.agents/.kit-backups/<id>/`. The explicit release, including both provider directories and build-time templates, stages at `.agents/.kit-incoming/<id>/codex/`. Journal recovery needs only installed helpers and retained state. Cleanup previews exact matching staging ledger entries; it preserves modified files, persistent helpers, BASE and backups. No blanket template/directory deletion or implicit snapshot pruning.

Rollback restores only results still matching the transaction's bytes/modes, or reverses the owned mixed block while retaining later outside edits. Later owned-file/block changes conflict and survive. Uninstall enumerates exact manifest ownership, removes pristine owned files and reverses owned mixed sections, retaining project-owned/excluded files and user hooks/settings. Modified files and absent BASE conflict; no whole-directory restore. BASE and backups remain for recovery; removing them requires a separate explicit prune task and preview.
