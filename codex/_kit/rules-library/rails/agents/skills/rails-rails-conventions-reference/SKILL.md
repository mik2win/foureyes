---
name: rails-rails-conventions-reference
description: Worked GOOD/BAD examples for this project's Ruby/Rails conventions plus the optional architectural patterns — value objects, query objects, form objects, custom validators, and focused concerns. CONSULT when you need an idiomatic Rails example (model structure order, service patterns, thin controllers, routing, jobs, migrations) or when introducing a value/query/form object, a custom validator, or a concern. This is reference loaded on demand — the routed rules themselves live in the `ruby-rails-conventions` rule.
---
# Ruby / Rails conventions — worked examples

## Context and action scope

Read applicable AGENTS guidance, .agents/PROJECT.md and the project rules INDEX baseline plus the selected pack rows. If the profile is missing or TEMPLATE, use verified guidance and safe source evidence; name missing facts before a dependent step. Read CONTEXT.md when present. Re-read relevant rows when the task/file scope expands; paths metadata does not load rules automatically. Use actual project roots and accepted conventions; examples do not establish architecture, versions, installed gems or commands. Resolve conflicting pack conventions through the accepted INDEX decisions before a verdict or edit.

Use the supplied task text/path as input data, never shell interpolation or a runtime macro. Ask unresolved scope questions in Russian; existing authorization covers the stated work. Use available read/search/edit capabilities with effective host permissions. Never access environment files, credentials, private keys/PEM, secret stores or database/connection settings without explicit authorization for that task and target. Prefer sanitized evidence; report suspected leaks by location only. Examples authorize no package installation, tests, linters, generators, server starts, migrations, database commands or remote calls. Never stage or commit. Return the complete result directly; no automatic fork, tool restriction or isolation is implied.

Read-only reference: consult only the addressed topic, return the relevant pattern and version/project limitations, and skip companions when rules suffice. Reading this reference grants no edits or workflow execution. Use the current task as the topic when no separate input is supplied. If no topic can be determined, ask for it in Russian before loading companions.


Companion to the `ruby-rails-conventions` rule. The rule states the conventions as imperative bullets; this skill holds the GOOD/BAD examples and the optional patterns. Read the reference file (in this skill's folder) for the topic you need:

- **Naming & OOP** — naming, safe navigation, SRP, DI, Tell-Don't-Ask, Law of Demeter, duck typing, Open/Closed, name-by-noun → [references/naming-oop.md](references/naming-oop.md)
- **Model structure** — 11-step order, enums with explicit integers → [references/model-structure.md](references/model-structure.md)
- **ActiveRecord** — N+1/includes, exists?, pluck, find_each, transactions, load_async, callbacks → [references/activerecord.md](references/activerecord.md)
- **Services** — noun naming, single `#call` vs facade, dependency rule → [references/services.md](references/services.md)
- **Controllers & routing** — thin controllers, RESTful resources, shallow nesting → [references/controllers-routing.md](references/controllers-routing.md)
- **Jobs & migrations** — idempotent jobs, reversible migrations, indexes, foreign keys → [references/jobs-migrations.md](references/jobs-migrations.md)
- **Optional: value / query / form objects** — when the simple approach is no longer enough → [references/value-query-form-objects.md](references/value-query-form-objects.md)
- **Optional: custom validators & concerns** — reusable validation, focused traits → [references/concerns.md](references/concerns.md)
