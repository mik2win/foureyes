# Codex stack packs

Packs supply optional language/framework/database rules and skills. Selection uses project evidence, then reconciles assumptions and scopes before activating instructions. Detection proposes a candidate; it never proves a datastore or authorizes installing dependencies, executing project code or reading credentials.

## Source and installed layout

```text
<pack>/
  pack.yaml
  AGENTS.md
  agents/rules/*.md
  agents/skills/<pack>-<source-name>/SKILL.md
  agents/skills/<pack>-<source-name>/agents/openai.yaml
  agents/skills/<pack>-<source-name>/references/*.md
```

Rules map to the pack's separate directory under .agents/rules; skills map to their declared names under .agents/skills, retaining the whole bundle. Pack AGENTS.md is a build-time entry index: reconcile its behavioral guidance against existing project policy, retain the accepted guidance in the pack section of the project rules INDEX, and translate its selected rows with installed links and reconciled scopes. Deduplicate common guidance against the baseline while retaining test/command/action boundaries. Never copy it over root AGENTS.md or install it as nested guidance. Its source-relative links describe the pack; installed rows point to the installed rules and skills. Pack metadata and source entry indexes remain build-time assets, with ownership recorded for cleanup.

Core skill names remain stable. Every pack skill uses `<pack>-<source-name>`, including postgres-pg-checklist and postgres-postgres-reference. Both directory and SKILL.md identity must match that exact name; rewrite callers explicitly. No unqualified aliases, filesystem-order winners or rule flattening. Two packs with the same source name retain separate meanings and destinations. Keep the original pack/provider/source name in provenance and preserve the source-derived implicit invocation policy in agents/openai.yaml; that policy does not authorize actions or prove native discovery.

### Choosing overlapping Ruby, Rails and PostgreSQL guidance

Prefer ruby for comprehensive Ruby/Rails layers or rails for the condensed server-view profile. Rails has no Ruby dependency. Selecting both is an explicit composition: reconcile conflicting or duplicate convention rows against project policy before activation, retaining separate bundles and destinations. Record the accepted adopt/relax/skip decisions and actual scopes in INDEX; unresolved conflicting rows stay pending. File copy order is never a policy decision.

| Entry family | Distinct installed meanings |
|---|---|
| code-review | Core code-review retains its generic evidence/verifier workflow. ruby-code-review uses the comprehensive stack checklist; rails-code-review uses the condensed Rails checklist plus tooling recommendations. Select the intended rubric/workflow explicitly; no alias changes core behavior. |
| write-tests | ruby-write-tests covers plain Ruby/spec_helper and optional Rails integration; rails-write-tests covers Rails/rails_helper, FactoryBot/Shoulda, requests, mailers and components. Both require an explicit request to write tests; neither runs a suite. |
| rspec-reference | ruby-rspec-reference retains plain Ruby objects and WebMock patterns; rails-rspec-reference retains Rails factories, model/request/system patterns. Each caller loads its own bundle. |
| pg-checklist | ruby-pg-checklist is the Rails/PostgreSQL checklist in the comprehensive language pack; postgres-pg-checklist is the independent datastore checklist, also applicable to non-Rails projects. Both remain read-only and distinguish missing evidence from inapplicability. |
| project-overview.md | Separate .agents/rules/ruby/project-overview.md and .agents/rules/rails/project-overview.md templates preserve their own sections. Reconcile shared facts with the project profile, retain existing values and route filled context only; do not overwrite one with the other. |
| rspec-testing.md | Separate Ruby and Rails rule paths retain their own test roots, helpers and data conventions. Reconcile applicable scopes before routing both; no flattened rspec-testing.md destination. |

Overlaps extend beyond filenames: comprehensive Ruby permits supported GlobalID job arguments and action-scoped I18n, while the condensed Rails profile prefers primitive job arguments and model-layer I18n. Choose the actual project policy explicitly. Naming/layer, testing, backend, UI and PostgreSQL type/index conventions also need reconciliation when multiple rows address the same files. A relaxation changes the conflicting convention, as well as its scope; it cannot silently route both contradictory policies. Inertia/SPA work may skip or relax Rails server-view UI rows and use an independently selected react-ts pack.

Updates follow the original provider/pack/source-name mapping. Kit-owned bundles keep separate pristine BASE and transformed hashes; local project context, adaptations and accepted INDEX decisions remain project-owned. An existing unqualified project skill or a changed namespaced destination is preserved and reported as a conflict. Pack removal or upstream renaming does not authorize deleting project adaptations or replacing another pack's variant.

## Metadata contract

The adjacent [schema](pack.schema.json) defines schema version 1. A consumer validates metadata, file existence, names, bundle references and dependency closure before planning writes. Missing required files, unsupported fields/probe forms, cycles, duplicate destinations or identity mismatches are errors. Never accept arbitrary shell strings as probes.

| Field | Meaning |
|---|---|
| schema_version / provider | 1 / codex |
| name / description | Pack directory identity and selection description |
| detect.any_of | Candidate when any safe evidence signal matches |
| depends_on | Explicit pack names only; an empty list adds nothing, including Rails→Ruby |
| installs | Rule filename, or conditional rule/when/probe/on_absent record; relative to agents/rules |
| entry_index | AGENTS.md; route-only build-time input |
| also_install | AGENTS.md for routing; agents/skills/ only when bundles are shipped; not arbitrary copy paths |
| skills | source_name and namespaced name for each shipped skill; exact bundle set |
| templates | Optional rule templates requiring project facts; preserve existing values |
| assumptions | Stable id, rule_file, expects, inspect probe, on_divergence; scope defaults to rule, or pack for a pack-wide prerequisite |
| notes | Optional product usage guidance |

### Safe evidence probes

A signal is exactly one of file, glob or path_exists, with an optional literal contains string on file/glob. Names and patterns are relative to the verified project root; absolute paths, `..` segments, unsafe categories and symlink traversal are errors. contains means a case-sensitive substring in permitted regular UTF-8 text, not a regex or executable command. A glob matches repository-relative files with `**` matching zero or more directories. path_exists checks existence only; a named database configuration path is never permission to read it.

Inspect only bounded project-local source/manifest candidates. Exclude environment files (.env and .env.*), secrets/credentials/auth/session/transcript/memory stores, private keys/PEM, VCS internals, agent configuration/staging/backup stores, dependency/vendor/build/cache directories and symlinks. Database/connection configuration is existence-only unless its exact task/target read is authorized; use sanitized evidence for confirmation. Never import setup.py, execute probes through a shell, invoke package managers or connect to a service. Unknown/unsafe/unreadable evidence is UNKNOWN, not absent. Store cited path/signal and status without copying file contents or sensitive values.

Probe forms are a signal, an any_of group of signals, or an inspect prompt for judgment from permitted evidence. any_of is PRESENT if any signal is PRESENT, ABSENT only if all are ABSENT, otherwise UNKNOWN. An inspect probe is PENDING until evidence or an accepted project decision resolves it; do not turn prose into code. For detection, UNKNOWN/PENDING requires review before selection; a project with only ABSENT candidates stays generic-only. A user may explicitly select a pack, subject to the same prerequisites.

### Conditional rules and assumptions

An unconditional rule enters the proposal for a selected pack. A conditional rule enters only on PRESENT evidence or an explicit recorded selection. ABSENT applies on_absent: skip records an exclusion; ask records a pending decision. UNKNOWN/PENDING blocks that conditional decision until reviewed, even for on_absent: skip. Never silently install or skip on uncertainty.

Reconcile every assumption on an existing project before activating its affected rule. MATCH retains the proposed convention. DIVERGENT or UNKNOWN follows on_divergence: ask blocks that rule until the user chooses adopt, relax or skip; skip excludes it; adopt/relax require an accepted decision, not an unattended rewrite. Adopt changes project practice only within the authorized task; relax adjusts the rule to actual practice; skip leaves the affected rule unrouted. A scope: pack prerequisite gates all that pack's rules, skills and rows. PostgreSQL confirmation uses this scope, so a false-positive Rails/path candidate installs no PostgreSQL artifacts.

### Scope and repeat behavior

Inspect actual source/test/frontend/migration/query roots and propose tight repository-relative scopes for each selected rule. Update both paths metadata and INDEX rows. A template's broad glob is a discovery default; never replace an existing narrower scope, add broad fallback rows, create absent architecture folders or infer commands from examples. Scope expansion and changed assumption evidence require an explicit decision. Preserve project-owned rules/INDEX rows and existing selection, relaxation and exclusion decisions.

Plan all names and destinations before writes. An existing project-owned destination, duplicate skill identity or divergent owned file yields an explicit conflict with source, target and reason; preserve its bytes until resolved. Do not overwrite through directory globs. Record pack selection/evidence, conditional results, assumption decisions, scope mappings, exclusions, original names, source and transformed hashes, transform version and accessible pristine BASE bytes under the project's ownership manifest contract. Hashes alone do not enable a merge. Keep build-time files separate from installed runtime files.

Identical source/evidence/accepted decisions produces the same sorted mapping and no writes to unchanged destinations. Reuse accepted decisions while their evidence and affected source are unchanged. Preserve local-only adaptations on update; use BASE/MINE/THEIRS for upstream changes and expose both-changed or unavailable-BASE conflicts. Re-evaluation of a skipped rule proposes a decision instead of deleting or resurrecting local work. A no-match project receives generic context only and no invented stack.

## Reading and action boundaries

Rule INDEX rows are explicit reads, not a native path loader. Select relevant rule sections by task and actual file scope; re-read when scope expands. Substantial SQL/DDL examples stay in the PostgreSQL reference bundle and are loaded only for the addressed topic, with load/skip gates in each companion. A missing selected dependency is an error; never substitute another provider's source or another pack's same-name skill. Optional neighboring packs are not hard dependencies.

Examples, references and probes grant no permission to run tests, linters, formatters, servers, package installation, migrations or SQL. Use only authorized project commands and sanitized evidence. Database configuration and connection settings that may contain credentials require explicit task/target authorization. Production, remote and destructive actions remain operator decisions; skill/rule metadata is instruction and routing, separate from runtime enforcement.
