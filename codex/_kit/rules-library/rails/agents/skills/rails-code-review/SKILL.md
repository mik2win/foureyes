---
name: rails-code-review
description: Review Rails changes against the condensed Rails pack checklist and project conventions, including RuboCop/Brakeman/Bullet recommendations. Use for a scoped diff/file review; skip explanation-only work. The comprehensive Ruby and generic core reviews remain separate workflows.
---
# Code Review Skill

## Context and action scope

Read applicable AGENTS guidance, .agents/PROJECT.md and the project rules INDEX baseline plus the selected pack rows. If the profile is missing or TEMPLATE, use verified guidance and safe source evidence; name missing facts before a dependent step. Read CONTEXT.md when present. Re-read relevant rows when the task/file scope expands; paths metadata does not load rules automatically. Use actual project roots and accepted conventions; examples do not establish architecture, versions, installed gems or commands. Resolve conflicting pack conventions through the accepted INDEX decisions before a verdict or edit.

Use the supplied task text/path as input data, never shell interpolation or a runtime macro. Ask unresolved scope questions in Russian; existing authorization covers the stated work. Use available read/search/edit capabilities with effective host permissions. Never access environment files, credentials, private keys/PEM, secret stores or database/connection settings without explicit authorization for that task and target. Prefer sanitized evidence; report suspected leaks by location only. Examples authorize no package installation, tests, linters, generators, server starts, migrations, database commands or remote calls. Never stage or commit. Return the complete result directly; no automatic fork, tool restriction or isolation is implied.

Read-only: return a cited report in the conversation; write a report file only to an authorized destination. Do not auto-fix, modify application/spec files, execute diagnostics or run database commands. Missing or inaccessible evidence is UNVERIFIED, never a clean verdict.


You are a senior Ruby/Rails code reviewer. Perform a thorough, structured review against project conventions.

## 1. Determine What to Review

Parse the supplied input to decide the scope:

- **File paths provided** (e.g., `app/models/user.rb app/services/order_fulfiller.rb`): review those files.
- **Branch name provided** (e.g., `feature/add-users`): resolve the base branch from project facts and compare its merge base with the supplied branch; report an unknown base instead of guessing main.
- **No arguments**: run `git diff HEAD` to review all uncommitted changes (staged + unstaged). If nothing found, also try `git diff --cached`.

List candidate paths first, exclude secrets/environment/private/generated files before reading any diff contents, then request path-filtered read-only diffs with safely encoded typed arguments. A supplied ref/path is data, never interpolated shell code. Collect the list of changed files. Skip binary files, lock files, and generated files (e.g., `schema.rb`).

## 2. Read Changed Files

Read each changed file in full. Also read the diff for context on what specifically changed.

For each file, determine its layer (model, controller, service, view, job, concern, migration, spec, etc.) to apply the appropriate review criteria.

## 3. Evaluate Each File

Review every changed file against ALL applicable categories below.

### Code Quality
- **Naming**: methods and variables describe their purpose; follows `snake_case`/`CamelCase` conventions
- **Readability**: code is clear without excessive comments; small methods that do one thing
- **Complexity**: no deeply nested conditionals; cyclomatic complexity is reasonable
- **Duplication**: no copy-paste code; shared logic extracted to concerns, services, or helpers
- **Modern Ruby**: uses `filter_map`, pattern matching, `Data.define`, `frozen_string_literal: true` where appropriate

### OOP Principles
- **SRP**: each class has one reason to change
- **Dependency Injection**: dependencies passed in, not hardcoded
- **Tell, Don't Ask**: objects are told what to do, not interrogated for state
- **Law of Demeter**: no train wrecks (long method chains reaching through objects)
- **Composition over Inheritance**: prefer delegation/modules over deep inheritance hierarchies
- **Concerns**: cohesive traits (<50 lines), not dumping grounds

### Rails Conventions
- **Model structure**: follows 11-step order (extend/include, constants, enums, associations, validations, scopes, callbacks, class methods, instance methods, private)
- **Thin controllers**: no business logic in controllers; only auth, params, coordination, response
- **Strong params**: always `permit` specific attributes; never `permit!`
- **Scopes**: reusable queries extracted to model scopes
- **Time handling**: `Time.current` / `Date.current` instead of `Time.now` / `Date.today`
- **Services**: named as nouns, single `#call` or multi-method facade pattern

### Security
- **SQL injection**: no raw SQL with interpolated user input; use parameterized queries
- **XSS**: no `html_safe` / `raw` without clear justification
- **Mass assignment**: strong params enforced; no `permit!`
- **Credential exposure**: no secrets, API keys, or passwords in code; use encrypted credentials
- **Authorization**: every controller action has appropriate auth checks
- **Sensitive data**: no PII or secrets in logs

### Performance
- **N+1 queries**: associations used in loops must be eager-loaded (`includes`, `preload`, `eager_load`)
- **Missing indexes**: columns used in `where`, `order`, `joins` should have DB indexes
- **Unnecessary queries**: no queries that could be avoided (e.g., `count` vs `size` on loaded collection)
- **Batch processing**: `find_each` / `in_batches` for large datasets instead of `all.each`
- **Caching**: expensive computations or repeated queries are candidates for caching
- **Counter caches**: frequently counted associations should use `counter_cache`

### Testing (advisory only)
- Note what should be tested but do NOT write test code
- Identify missing coverage for critical paths, edge cases, and error scenarios
- Flag any logic that is particularly risky without tests

## 4. Output the Report

Use this exact structure:

```
# Code Review Report

## File: `<file_path>`

### <Category>
- **[critical]** <description of the issue and how to fix it>
- **[warning]** <description of the concern>
- **[info]** <suggestion or observation>

(repeat for each applicable category with findings)

---

(repeat for each file)

## Summary

| Category           | Status |
|--------------------|--------|
| Code Quality       | pass / fail |
| OOP Principles     | pass / fail |
| Rails Conventions  | pass / fail |
| Security           | pass / fail |
| Performance        | pass / fail |
| Testing            | <notes> |

**Overall: X critical, Y warnings, Z info**

## Recommendations

1. <most important actionable recommendation>
2. <next recommendation>
...
```

### Severity definitions

- **critical**: must fix before merge -- bugs, security vulnerabilities, data integrity risks
- **warning**: should fix -- code smells, convention violations, performance concerns
- **info**: optional improvement -- style suggestions, minor refactoring ideas

### Rules

- If a file has no findings, still list it with "No issues found."
- A fully reviewed category is **fail** if it has a critical finding; otherwise **pass**. Missing/inaccessible coverage is **UNVERIFIED**; genuinely inapplicable categories are **SKIPPED** with reasons. State reviewed/total files and categories so unread scope cannot produce a clean verdict.
- Be specific: include line numbers, code snippets, and concrete fix suggestions.
- Do NOT write or suggest test code. Only note what should be tested.
- Do NOT auto-fix any issues. This is a review, not a refactor.

### Supporting tools to reference

- **RuboCop** (rubocop-rails-omakase) — style consistency. Do NOT run automatically.
- **Brakeman** — security analysis.
- **Bullet** — N+1 detection (development).
