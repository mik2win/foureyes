---
name: postgres-postgres-reference
description: "Consult PostgreSQL SQL/DDL examples for types, indexes, constraints, windows, CTEs, isolation, maintenance, security and Rails patterns. Use when a specific PostgreSQL pattern is needed; skip readiness audits and general code review."
---
# PostgreSQL worked examples

Read-only reference for a specific SQL/DDL question. Return the relevant pattern with its applicability and version constraints; no commands, migrations, package installation or project writes follow from consulting it. If no topic is supplied, identify the current PostgreSQL question or ask for it in Russian before loading companions.

Read applicable AGENTS guidance, project profile and INDEX baseline plus relevant PostgreSQL rows. A missing/TEMPLATE profile does not block a standalone explanation, but project-specific commands, schema roots, server/framework versions and topology must come from verified project facts. Read CONTEXT.md when present and needed for terminology. No required legacy root guidance or fixed Rails directory layout exists.

- [Universal examples](references/universal.md): load only for the requested types/indexes/windows/CTEs/isolation/maintenance/security/backup/monitoring/replication/schema/version pattern; skip when routed principles suffice or the need is solely Rails-specific.
- [Rails examples](references/rails.md): load only for an actual Rails/PostgreSQL migration, ActiveRecord, pooling, multi-DB, FTS/JSONB/range/view/partition/RLS/Solid Queue pattern; skip non-Rails tasks and topics answered by the universal companion alone.

Each companion is independently optional until its topic is needed; a missing required file is an error, never a reason to read another provider or another pack. Read only the addressed sections, not the full library by default. Example roots, hooks, schemas and commands are illustrative; adapt to accepted project conventions and confirm the installed versions before using a version-specific API.

EXPLAIN ANALYZE executes its query. SQL, DDL, maintenance, backup, restore, backend termination and failover examples are operator proposals; do not execute them or connect to a database through this reference. Do not read environment files, secrets, database configuration or connection settings without explicit task/target authorization. Use placeholders and sanitized evidence; do not expose credentials in output.

## See also

$postgres-pg-checklist audits readiness and records missing evidence explicitly. The rules INDEX routes lean PostgreSQL principles; core $code-review and $perf apply only when installed and relevant. Consulting this bundle does not invoke those workflows.
