---
name: teardown
description: "Preview and safely clean kit staging, uninstall owned Codex paths, or roll back one transaction while preserving project and later user edits. Use for removal, leftovers or recovery; skip installation/update (bootstrap/update-kit)."
---
# Teardown or recover the kit

Read the existing `.agents/PROJECT.md` if present, applicable AGENTS guidance and relevant INDEX rows. Missing profile permits read-only ownership detection. Read the [lifecycle contract](../../docs/kit-lifecycle.md) for exact command surfaces, journal and mixed-section recovery; skip pack selection and install details. Output a concrete path/section preview, preserved files/conflicts and recovery transaction.

Determine requested scope from the user task: cleanup of one transaction's staged build-time payload, rollback of one transaction, or uninstall. Ask in Russian only if scope is missing. Authorization persists; do not ask again for an explicitly requested concrete scope. Always prepare and show the exact preview before deletion and apply only its unchanged --plan. If the user requested a proposal alone, stop with that preview.

Use installed `.agents/tools/kit-lifecycle.py` (Python 3.11+), --project and, for cleanup/rollback, --transaction. No source checkout is required. Do not use rsync, git checkout/reset/clean or restore a whole .agents/.codex directory. Trust storage, credentials, .claude/CLAUDE.md, app code, CONTEXT.md, ADRs, project backlog, profiles/context and unmanifested user files are outside teardown ownership.

- **Cleanup:** inspect the exact staged ledger from `.agents/.kit-backups/<id>/journal.json`; preview only matching owned files under `.agents/.kit-incoming/<id>/codex/`, covering both .agents and .codex build-time inputs. Modified staging conflicts and is retained. Only empty transaction-owned staging directories may be removed. Installed helpers, BASE and backups remain. Never glob-delete _kit/templates or arbitrary leftovers with no ownership record.
- **Rollback:** preview the preimages/created-file ledger for the named transaction. Restore a touched file only while its current hash and mode still match that transaction's result. Preserve later edits outside managed blocks by reversing only the owned block. A later owned-file/block edit conflicts and stays untouched. An incomplete journal can be resumed; do not restore wholesale over newly added user settings or skills.
- **Uninstall:** enumerate exact manifest entries, never directory membership. Delete only pristine kit-owned bytes/modes. Restore/remove only the unmodified owned block in AGENTS, INDEX, .gitignore and config; retain all outside content and user hook JSON entries. Project-owned and intentionally excluded paths survive. Modified/adapted owned files and missing BASE produce explicit conflicts; resolve them through an authorized reviewed decision rather than claiming full removal. BASE/snapshots persist for recovery; pruning is a separate explicit task with a concrete owned-path preview.

Run dry-run first. Explain every conflict with path and reason and preserve the existing bytes; conflicts block apply. Report removed/restored paths, retained project content and unresolved adaptations. The operation is idempotent for already absent owned paths. After verification, do not start bootstrap/update or change native hook trust on the user's behalf.
