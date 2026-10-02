---
name: ruby-ruby-idioms
description: Reference for idiomatic Ruby standard-library usage — Enumerable patterns, blocks/procs/lambdas, hash/array/Set/Range idioms, File/IO, freeze patterns, Comparable/Enumerable mixins, and stdlib logging. CONSULT when writing or reviewing Ruby and unsure which stdlib tool or idiom fits — choosing between map / each_with_object / filter_map / tally, Set vs Array, block vs lambda vs proc, dig/fetch, ranges, execute-around, or frozen-string patterns. This is reference knowledge loaded on demand, not an always-on rule.
---
# Ruby standard library and functional idioms

## Context and action scope

Read applicable AGENTS guidance, .agents/PROJECT.md and the project rules INDEX baseline plus the selected pack rows. If the profile is missing or TEMPLATE, use verified guidance and safe source evidence; name missing facts before a dependent step. Read CONTEXT.md when present. Re-read relevant rows when the task/file scope expands; paths metadata does not load rules automatically. Use actual project roots and accepted conventions; examples do not establish architecture, versions, installed gems or commands. Resolve conflicting pack conventions through the accepted INDEX decisions before a verdict or edit.

Use the supplied task text/path as input data, never shell interpolation or a runtime macro. Ask unresolved scope questions in Russian; existing authorization covers the stated work. Use available read/search/edit capabilities with effective host permissions. Never access environment files, credentials, private keys/PEM, secret stores or database/connection settings without explicit authorization for that task and target. Prefer sanitized evidence; report suspected leaks by location only. Examples authorize no package installation, tests, linters, generators, server starts, migrations, database commands or remote calls. Never stage or commit. Return the complete result directly; no automatic fork, tool restriction or isolation is implied.

Read-only reference: consult only the addressed topic, return the relevant pattern and version/project limitations, and skip companions when rules suffice. Reading this reference grants no edits or workflow execution. Use the current task as the topic when no separate input is supplied. If no topic can be determined, ask for it in Russian before loading companions.


Based on Ruby docs. Read the reference file (in this skill's folder) for the topic you need:

- **Enumerable** — core trio, each_with_object, flat_map/filter_map/tally, group_by/chunk, lookups, including Enumerable in your own classes → [references/enumerable.md](references/enumerable.md)
- **Blocks, procs, lambdas** — when to use what, execute-around, yielding with args → [references/blocks-procs.md](references/blocks-procs.md)
- **Hash / Array / Set** — symbol vs string keys, dig/fetch, slice/except/merge, Set for O(1) membership, each_cons/each_slice, readable predicates → [references/hash-array-set.md](references/hash-array-set.md)
- **Ranges** — iteration, case matching, slicing, membership, `cover?` → [references/ranges.md](references/ranges.md)
- **File and IO** — block form, read strategies, path building → [references/file-io.md](references/file-io.md)
- **Freeze patterns** — `frozen_string_literal`, chilled strings, frozen constants → [references/freeze.md](references/freeze.md)
- **Comparable / Enumerable mixins** — define `<=>`/`each` in your own classes → [references/comparable-enumerable.md](references/comparable-enumerable.md)
- **Structured logging** — stdlib Logger via DI, level discipline, never log secrets → [references/logging.md](references/logging.md)
