---
name: postgres-pg-checklist
description: "Audit PostgreSQL production readiness: schema, indexes, constraints, pools, migrations, monitoring, backup and security, with cited status and remediation. Use for a PostgreSQL readiness checklist; skip general code review and isolated query tuning."
---
# PostgreSQL production checklist

Produce a read-only report in the conversation for the requested project/datastore scope. Write a durable report only to a path the user authorized. This workflow audits readiness; it does not fix schema, run migrations, execute SQL or connect to a database. Missing runtime evidence remains UNVERIFIED and cannot establish production readiness.

## Context and scope

Read applicable AGENTS guidance, the project profile and rules INDEX baseline plus PostgreSQL rows. If the profile is missing or TEMPLATE, use verified facts from applicable guidance and safe source files; report missing facts before dependent checks. Read CONTEXT.md when present for domain vocabulary. Confirm the datastore and ask in Russian for missing scope if it cannot be identified. Use the actual language/framework, schema/migration/query roots and deployment topology; Rails paths below are examples, never required roots.

Inspect safe schema and migration sources (for example db/schema.rb, db/structure.sql or the actual SQL/Alembic roots), dependency declarations and safe worker/thread evidence. Environment files, credentials, private keys, database configuration and connection settings that may contain secrets require explicit authorization for the specific task/target. Prefer user-supplied sanitized evidence. Do not open them merely because this checklist was selected; do not print connection strings or credential values in a report. No shell/package/database probe is needed.

## Checklist

Evaluate every item. Use PASS for observed supporting evidence, FAIL for an observed violation, SKIPPED only for a demonstrated inapplicable item, and UNVERIFIED for missing/unsafe/inaccessible evidence or a check requiring runtime/remote proof. Backups and restore drills without proof are UNVERIFIED. Framework-specific items may be SKIPPED with a reason on a non-Rails project. Qualify version-dependent advice against the actual server, driver and pooler; examples are not measurements. Every result needs a source location or a precise missing-evidence reason.

### Schema Design
- [ ] All foreign keys have corresponding database indexes
- [ ] `bigint` (IDENTITY/BIGSERIAL) used over `integer` (SERIAL) for primary keys
- [ ] `text` used instead of `varchar(n)` (PostgreSQL treats them identically; `text` avoids arbitrary limits)
- [ ] `timestamptz` used instead of `timestamp` (Rails `datetime` maps to `timestamp without time zone` by default)
- [ ] `citext` used for case-insensitive text fields (emails, usernames) instead of `lower()` indexes
- [ ] UUID primary keys where appropriate (distributed systems, public-facing IDs)
- [ ] No unnecessary `null: true` on columns that should always have values

### Indexes
- [ ] Every foreign key column is indexed
- [ ] Columns used in `WHERE`, `ORDER BY`, and `GROUP BY` are indexed
- [ ] Polymorphic associations have composite index on `[type, id]`
- [ ] Unique validations backed by unique database indexes
- [ ] No redundant indexes (e.g., index on `[a]` when `[a, b]` composite index exists)
- [ ] Partial indexes used where applicable (e.g., `where: "deleted_at IS NULL"`)
- [ ] GIN/GiST indexes for JSONB, array, or full-text search columns

### Constraints
- [ ] `NOT NULL` constraints on all required columns
- [ ] `CHECK` constraints for enum-like values (or PostgreSQL enums)
- [ ] Unique constraints where business rules require uniqueness
- [ ] Foreign key constraints defined at database level (not just Rails associations)
- [ ] `DEFAULT` values set for columns that have sensible defaults

### Connection Pool
- [ ] Per-process pool covers concurrent DB-using threads (including co-located workers); aggregate pools across processes/instances fit the server connection budget
- [ ] PgBouncer configured for production (or justified reason for direct connections)
- [ ] Prepared-statement and advisory-lock settings match the observed PgBouncer mode, version and client support
- [ ] Connection timeout configured (`connect_timeout`, `statement_timeout`)
- [ ] `idle_timeout` and `reaping_frequency` set for connection cleanup
- [ ] Advisory lock configuration for Solid Queue / GoodJob if applicable

### Migrations
- [ ] All migrations are reversible (`change` method or `up`/`down` pair)
- [ ] No data manipulation in schema migrations (use data migrations or rake tasks)
- [ ] `add_index` uses `algorithm: :concurrently` for large tables (with `disable_ddl_transaction!`)
- [ ] `add_column` with `default` uses database-level default (Rails 5+) instead of backfill
- [ ] `remove_column` preceded by `ignored_columns` in the model
- [ ] `add_reference` includes `index: true` (or `index: { algorithm: :concurrently }`)
- [ ] Strong migrations gem (`strong_migrations`) installed and configured

### Monitoring
- [ ] `pg_stat_statements` extension enabled for query analysis
- [ ] `query_log_tags` configured (Rails 7+) to tag queries with controller/action
- [ ] `auto_explain` configured for slow queries (threshold set appropriately)
- [ ] Database metrics exported (connections, cache hit ratio, table bloat, replication lag)
- [ ] Slow query logging enabled (`log_min_duration_statement`)
- [ ] Lock monitoring in place for deadlock detection

### Backup & Recovery
- [ ] WAL archiving configured for continuous backup
- [ ] Point-in-Time Recovery (PITR) tested and documented
- [ ] Backup restoration tested on a schedule
- [ ] Logical backups (`pg_dump`) for individual table recovery
- [ ] Replication configured (streaming or logical) for HA
- [ ] RTO and RPO defined and validated

### Security
- [ ] `scram-sha-256` authentication (not `md5` or `trust`)
- [ ] SSL/TLS required for all connections (`sslmode=verify-full` or `require`)
- [ ] Minimal role privileges (app user is not superuser; separate migration user)
- [ ] Row-Level Security (RLS) for multi-tenant applications
- [ ] `search_path` set explicitly to prevent schema injection
- [ ] Database user password rotated on a schedule
- [ ] `pg_hba.conf` restricts access by IP/subnet


## Report contract

State the datastore, environment, observed schema sources, scope and topology. Include one row per checklist item with ID, category, item, PASS/FAIL/SKIPPED/UNVERIFIED, cited evidence or reason, and affected scope. For each FAIL, give current evidence, specific remediation, priority and any irreversible/locking constraint. Remediation remains a proposal; existing primary keys or types require a migration plan, not an automatic conversion.

Report totals for all four states and rank the fixes. Required FAIL or UNVERIFIED items block a readiness verdict. A local source audit cannot establish deployed backup, TLS, role privileges, replication or restore health; name the evidence the operator must supply. No source-only report is a complete production certification.

## Hard rules

- Read actual authorized evidence; do not infer runtime success from configuration or missing files.
- Preserve every checklist category; do not count inaccessible evidence as SKIPPED or PASS.
- Do not auto-fix, execute database commands, install packages, modify project files or access credentials.
- Return the complete report directly; no forked-context or native-memory prerequisite.
- Existing task authorization governs writes; skill selection grants none.

## See also

$postgres-postgres-reference supplies SQL/DDL examples when remediation needs a pattern. Core $code-review covers general code review and $perf covers broader measured performance investigation when those skills are installed; recommend them without silently starting another workflow.
