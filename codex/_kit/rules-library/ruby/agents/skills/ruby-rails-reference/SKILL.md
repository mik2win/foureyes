---
name: ruby-rails-reference
description: Worked code examples for this project's Rails layer conventions — models, ActiveRecord queries, database/migrations, controllers & routing, business logic (services/forms/ policies), background jobs, caching & storage, and security. CONSULT when implementing or reviewing a Rails layer and you need the idiomatic example (model structure, N+1 fixes, service patterns, thin controllers, idempotent jobs, caching, strong params/SQL safety). Reference loaded on demand — the routed rules live in the matching `rails-*` rules.
---
# Rails layer conventions — worked examples

## Context and action scope

Read applicable AGENTS guidance, .agents/PROJECT.md and the project rules INDEX baseline plus the selected pack rows. If the profile is missing or TEMPLATE, use verified guidance and safe source evidence; name missing facts before a dependent step. Read CONTEXT.md when present. Re-read relevant rows when the task/file scope expands; paths metadata does not load rules automatically. Use actual project roots and accepted conventions; examples do not establish architecture, versions, installed gems or commands. Resolve conflicting pack conventions through the accepted INDEX decisions before a verdict or edit.

Use the supplied task text/path as input data, never shell interpolation or a runtime macro. Ask unresolved scope questions in Russian; existing authorization covers the stated work. Use available read/search/edit capabilities with effective host permissions. Never access environment files, credentials, private keys/PEM, secret stores or database/connection settings without explicit authorization for that task and target. Prefer sanitized evidence; report suspected leaks by location only. Examples authorize no package installation, tests, linters, generators, server starts, migrations, database commands or remote calls. Never stage or commit. Return the complete result directly; no automatic fork, tool restriction or isolation is implied.

Read-only reference: consult only the addressed topic, return the relevant pattern and version/project limitations, and skip companions when rules suffice. Reading this reference grants no edits or workflow execution. Use the current task as the topic when no separate input is supplied. If no topic can be determined, ask for it in Russian before loading companions.


Companion to the `rails-*` layer rules. Read the reference file (in this skill's folder) for the layer you're working in:

- **Models** — structure order, enums, associations, scopes, callbacks → [references/models.md](references/models.md)
- **ActiveRecord queries** — N+1, eager loading, batching, indexes-in-queries → [references/queries.md](references/queries.md)
- **Database & migrations** — zero-downtime, types, indexes, constraints → [references/database.md](references/database.md)
- **Controllers & routing** — thin controllers, REST, status codes, routes → [references/controllers-routing.md](references/controllers-routing.md)
- **Business logic** — services, forms, policies, queries, value objects → [references/business-logic.md](references/business-logic.md)
- **Background jobs** — idempotency, retries, primitive args, Solid Queue → [references/background-jobs.md](references/background-jobs.md)
- **Caching & storage** — fragment/Russian-doll caching, Solid Cache, storage → [references/caching-storage.md](references/caching-storage.md)
- **Security** — strong params, SQL safety, html_safe, auth, secrets → [references/security.md](references/security.md)
