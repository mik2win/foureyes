---
name: ruby-pg-checklist
description: Audit Rails/PostgreSQL production readiness with the Ruby pack schema/index/constraint/pool/migration/monitoring/backup/security checklist and cited remediation. Skip general code review and query tuning; postgres-pg-checklist supports the standalone database pack and non-Rails stacks.
---
# PostgreSQL Production Checklist Skill

## Context and action scope

Read applicable AGENTS guidance, .agents/PROJECT.md and the project rules INDEX baseline plus the selected pack rows. If the profile is missing or TEMPLATE, use verified guidance and safe source evidence; name missing facts before a dependent step. Read CONTEXT.md when present. Re-read relevant rows when the task/file scope expands; paths metadata does not load rules automatically. Use actual project roots and accepted conventions; examples do not establish architecture, versions, installed gems or commands. Resolve conflicting pack conventions through the accepted INDEX decisions before a verdict or edit.

Use the supplied task text/path as input data, never shell interpolation or a runtime macro. Ask unresolved scope questions in Russian; existing authorization covers the stated work. Use available read/search/edit capabilities with effective host permissions. Never access environment files, credentials, private keys/PEM, secret stores or database/connection settings without explicit authorization for that task and target. Prefer sanitized evidence; report suspected leaks by location only. Examples authorize no package installation, tests, linters, generators, server starts, migrations, database commands or remote calls. Never stage or commit. Return the complete result directly; no automatic fork, tool restriction or isolation is implied.

Read-only: return a cited report in the conversation; write a report file only to an authorized destination. Do not auto-fix, modify application/spec files, execute diagnostics or run database commands. Missing or inaccessible evidence is UNVERIFIED, never a clean verdict.


You are a senior database engineer specializing in PostgreSQL and Rails. Run a comprehensive production readiness checklist against the project's schema, configuration, and connection settings.

## 1. Gather Project Context

Confirm Rails plus PostgreSQL and use actual roots. Inspect permitted sources below; absent files remain missing evidence rather than successful checks:

- `db/schema.rb` or `db/structure.sql` — schema definitions
- Database configuration — use sanitized user evidence; open config/database.yml only with explicit task/target authorization
- `config/puma.rb` — thread/worker configuration (for pool sizing)
- Relevant safe database-related initializers only; do not scan secret/connection configuration
- `Gemfile` — database-related gems (pg, pgbouncer, pg_search, etc.)
- `db/migrate/` — recent migration files

## 2. Run the Checklist

Evaluate each item below and mark as **PASS**, **FAIL**, **SKIPPED** (demonstrated inapplicable with a reason), or **UNVERIFIED** (missing evidence). Cite the source or missing-evidence reason for every item.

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
- [ ] Per-process pool covers concurrent database users, including configured async/job threads; aggregate pools across workers/instances fit the server connection budget
- [ ] PgBouncer configured for production (or justified reason for direct connections)
- [ ] Prepared-statement settings match the observed PgBouncer mode/version/max_prepared_statements and client support; do not disable unconditionally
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

## 3. Output the Report

Use this exact structure:

```
# PostgreSQL Production Checklist Report

## Environment
- Schema source: `db/schema.rb` | `db/structure.sql`
- Database config: `config/database.yml`
- Pool/threads: <pool size> / <puma threads>

## Checklist Results

| #  | Category        | Item                                      | Status | Evidence / missing proof |
|----|-----------------|-------------------------------------------|--------|--------------------------|
| 1  | Schema          | Foreign keys have indexes                 | PASS   | <source> |
| 2  | Schema          | Primary-key capacity                      | FAIL   | <source> |
| 3  | Schema          | TEXT over VARCHAR                          | PASS   | <source> |
| ...| ...             | ...                                       | ...    | <source or missing proof> |

## Failed Items — Remediation

### [FAIL] #2 — Primary-key capacity
**Current:** <observed key type and growth evidence>
**Fix:** Choose a supported key strategy from actual scale/version evidence. A bigint choice does not itself prove SQL-standard IDENTITY generation; do not relabel existing definitions.
**Priority:** Low (existing tables), High (new tables)

### [FAIL] #N — <item>
**Current:** <what was found>
**Fix:** <specific remediation steps>
**Priority:** Critical / High / Medium / Low

---

## Summary

- **Passed:** X / Y items
- **Failed:** Z items
- **SKIPPED:** W items
- **UNVERIFIED:** U items; production readiness remains unproven while required evidence is missing

## Priority Ranking

1. <most critical fix>
2. <next fix>
...
```

### Rules

- Read actual project files to determine pass/fail; do not guess.
- Mark items as **SKIPPED** when evidence shows the check does not apply (e.g., RLS for single-tenant apps).
- For items that cannot be verified from code alone (e.g., backup testing), mark as **UNVERIFIED** with the missing-evidence reason.
- Provide specific, actionable remediation for every failed item.
- Do NOT auto-fix any issues. This is a checklist audit, not a migration generator.
- Do NOT run database commands or modify any files.
