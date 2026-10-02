# PostgreSQL pack routing

This is a build-time reading index. Install selected rules under the pack's own directory and translate the rows below into the project rules INDEX. Do not copy this file over root AGENTS.md. Read the project profile, applicable AGENTS guidance and INDEX baseline before pack rows; reconsider relevance when scope expands. Frontmatter paths are routing metadata, not an automatic loader.

Use actual project roots and approved conventions. Reconcile the pack assumptions before activating affected rules; preserve existing project scopes and exclusions. Examples and preferred tools do not authorize dependency installation or invent project commands. Run only authorized commands from the project profile; never stage or commit. Do not inspect environment files, credentials or connection settings without explicit task/target authorization.

Briefly describe the intended implementation and why before editing. Prefer readable SQL and the simpler approach. Migrations and production configuration changes remain reviewed operator actions; destructive SQL requires explicit authorization for the concrete operation and target. Never expose connection credentials.

Confirm PostgreSQL before activating this pack. A migration directory or a database configuration pathname alone does not identify the datastore. The Rails rule is conditional on Rails plus confirmed PostgreSQL and requires no Ruby or Rails pack to function.

| When | Rule | Default scope to reconcile | Sections / references |
|---|---|---|---|
| Confirmed PostgreSQL schema, SQL, queries or DB design/review | [Universal](agents/rules/postgresql-universal.md) | Actual migrations, schema and SQL/query roots for any language | Types/indexes/query plans for query work; windows/CTEs when used; isolation/locks for transactions; VACUUM/connections/security/backups/monitoring/replication only for the corresponding operational design; normalization/version features/checklist as applicable |
| Selected: Rails on confirmed PostgreSQL | [Rails](agents/rules/postgresql-rails.md) | Actual Rails model/migration roots; configuration only with explicit authorization if it may contain credentials | Pooling/multi-DB for connection design; FTS/JSONB/arrays/ranges/generated columns/views/partitioning/RLS only when used; Rails monitoring/Solid Queue/checklist as applicable |

| Skill | Selection | Invocation |
|---|---|---|
| [Production checklist](agents/skills/postgres-pg-checklist/SKILL.md) | Scoped readiness audit with evidence and remediation; read-only | $postgres-pg-checklist; implicit eligible |
| [Worked examples](agents/skills/postgres-postgres-reference/SKILL.md) | The requested SQL/DDL pattern; companions loaded individually | $postgres-postgres-reference; implicit eligible |

Full worked examples remain in the reference skill's bundle. Read universal examples only for a universal SQL/DDL need, and Rails examples only for a Rails/PostgreSQL need. Skip both when the routed principles suffice. Missing required installed bundles are errors; do not substitute another pack's identically named source entry.
