---
name: update-kit
description: "Update or re-adapt an installed Codex kit in one pass using BASE/MINE/THEIRS, retained project facts, scopes and exclusions. Use for a newer release or same-version reconciliation; first install uses bootstrap, removal/rollback uses teardown."
---
# Update or re-adapt the kit

Read `.agents/PROJECT.md`, applicable AGENTS guidance and the rules INDEX baseline/relevant rows first. An installed manifest is required. A missing or TEMPLATE profile needs reconciliation, not a forced replacement. Output one update plan and transaction, preserved adaptations/scopes/decisions, conflicts and activation limits. Read the [lifecycle contract](../../docs/kit-lifecycle.md) before planning; read `$bootstrap`'s reconciliation instructions only for facts/packs/config that need review, skipping its first-install dispatch.

Use `.agents/tools/kit-lifecycle.py update` with explicit project and Codex release paths. Preview first, then apply only the identical reviewed --plan inside the authorized task. Newer releases and same-version re-adaptation use this same engine; never ask the user to copy the kit over an existing installation or run bootstrap separately. The source payload includes both .agents and .codex and its release helper dependencies. No Git mutations, home setup, trust writes or source-provider teardown.

## Classify with real content

Before the final update plan, use the [permission conversation](../../docs/permission-choices.md): summarize actual current restrictions, propose retaining them, ask in ordinary Russian text what workspace/path access, network/domains, remote intent or additional rules should change, and accept a free-text reply. Wait for it unless this project's choice was already supplied in the current operation. “Keep current” omits a replacement option; carry unspecified restrictions forward when translating changes into `permissions`. Do not reset local policy from release defaults or treat prose as native enforcement.

Manifest v2 keeps separate pristine source and transformed BASE blobs in `.agents/.kit-base/<sha256>`, original identities/provider/pack/name, transform version, installed hash/mode, ownership, accepted decisions and exclusions. Validate blob bytes against hashes before any merge. Hash-only legacy manifests may classify equality but cannot supply content; divergence with absent/corrupt BASE requires manual reconciliation. Never hash MINE as the pristine upstream BASE.

| BASE / MINE / THEIRS | Result |
|---|---|
| MINE = BASE | Take the new upstream version |
| THEIRS = BASE | Keep local adaptations |
| MINE = THEIRS | Converged, no content write |
| Both changed | Merge disjoint text edits from actual BASE; overlapping edits conflict with source/target/reason |
| MINE deleted | Conflict until explicitly restored or durably excluded |
| Removed upstream or deselected | Remove only pristine owned bytes/mode; adaptations conflict |
| Excluded | Preserve and never re-add |
| Unmanifested destination | Project-owned collision, even if identical bytes |

Never widen MINE's paths metadata or INDEX scopes from a broad upstream template. Scope expansion is an explicit rescope decision. Retain profile/context/ADRs/backlog and project skills; upstream has no ownership of them. Patch accepted profile sections only with their reviewed before_hash. Preserve outside text in AGENTS/INDEX/.gitignore/config blocks and user hook JSON entries; uncertain or overlapping ownership conflicts. Reconcile pack assumptions/conditionals/entry guidance with accepted revision tokens; changed evidence/source re-proposes decisions. Unresolved or contradictory conventions remain PENDING. Reuse unchanged decisions rather than interviewing the domain again.

## Apply and report

Preview collisions and before/after actions before writes. The helper atomically writes individual files with a preimage ledger and recoverable journal, installs runtime dependencies, advances pristine BASE and state only after the file actions. Interrupted transactions use resume from the journal; stale targets are conflicts, never excuses for overwriting later edits. For authoring adaptations, distinguish reusable upstream improvements from project-specific variants; renaming/removal remains an explicit decision, never a silent alias.

Report added/updated/merged/kept/excluded/removed/project-owned paths, changed evidence, suggested re-scopes, conflicts and native activation still to verify. Do not execute project tests, formatters, deploy or publication merely because a profile lists them. Offer keep/guarded rollback within existing authorization, then preview and clean only the transaction's owned staging. Keep BASE bytes and backups; never delete them as templates. End here; any smoke workflow is a recommendation for the user.
