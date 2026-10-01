# Rule routing

This is an explicit reading index, not a native loader or permission policy. Before edits or substantive review/design verdicts, read the baseline, then the matching rows for the task and repository-relative scope. Re-evaluate when scope expands. `paths:` in rule frontmatter is metadata that helps route reads; the conditions below determine relevance. A directory's presence never loads its whole contents.

| When | Rule | Scope / trigger | Reference reading |
|---|---|---|---|
| Every task (baseline) | [_generic/core.md](_generic/core.md) | Evidence, completion, decisions, reporting | Read long-form docs below only for the named need |
| Any file work | [_generic/code.md](_generic/code.md) | Names, comments, ingress validation, security | Project convention overrides apply |
| Code work or code review | [_generic/code-quality.md](_generic/code-quality.md) | Functions, seams, duplication, diff quality | Profile architecture/exemplars |
| Code work or error-handling review | [_generic/exception-patterns.md](_generic/exception-patterns.md) | Exceptions, async cancellation, error boundaries | None |
| Code/tests or coverage verdict | [_generic/testing.md](_generic/testing.md) | Behavior, test doubles, unhappy paths | Installed stack's test rules |
| Logging, telemetry, health or code instrumentation | [_generic/observability.md](_generic/observability.md) | Events, logs, correlation, metrics | [Observability](../docs/observability.md) for instrumentation design |
| SQL, DB models, queries or migrations | [_generic/sql.md](_generic/sql.md) | `**/*.sql`, `**/migrations/**`, `**/migrate/**`, `**/db/**`, `**/database/**`, `**/alembic/**`, `**/schema.rb`, `**/models/**`, `**/models.py`, `**/repositor*/**`, `**/queries/**` | Narrow metadata to actual project DB directories during reconciliation |
| External calls or blocking waits | [_generic/resilience.md](_generic/resilience.md) | Network, DB, queues, retries, deadlines | [Decision craft](../docs/decision-craft.md) for compensation |
| Integrating an external API | [_generic/external-api-integration.md](_generic/external-api-integration.md) | Client boundary/schema/provider docs | Profile integrations |
| Service/use-case orchestration | [_generic/service-layer.md](_generic/service-layer.md) | Entry shells, transactions, command/query split | Profile dependency direction |
| Publishing/subscribing to domain events | [_generic/domain-events.md](_generic/domain-events.md) | Event payloads, outbox, idempotent handlers | Resilience row also applies |
| Plans, specs or backlog work | [_generic/planning-artifacts.md](_generic/planning-artifacts.md) | `**/plans/**`, `**/backlog/**`, `**/_backlog/**`, `**/*plan*.md`, `**/*spec*.md`; also any task handed a plan | Producer/consumer gate must be checked |
| Concurrent plans or declared Wave/Owns | [_generic/parallel-wave-execution.md](_generic/parallel-wave-execution.md) | Concurrency and serialization points; skip for ordinary single-plan tasks | Planning-artifacts row also applies |
| Delegation or authoring roles/skills | [_generic/delegation.md](_generic/delegation.md) | `.codex/agents/**`, `.agents/skills/**`; also before any spawn | [Runtime](../docs/codex-runtime.md), [agent teams](../docs/agent-teams.md) only when evaluating team coordination |
| Authorized project-note persistence | [_generic/memory.md](_generic/memory.md) | Notes/handoff, role memory expectations | [Runtime](../docs/codex-runtime.md); no native-store access |

## On-demand docs

Read [review-output.md](../docs/review-output.md) for review output; [audience-altitude.md](../docs/audience-altitude.md) for conversation register; [decision-craft.md](../docs/decision-craft.md) for priced decisions; [claims-audit-patterns.md](../docs/claims-audit-patterns.md) for prose-contract checks; [prompt-patterns.md](../docs/prompt-patterns.md) for prompt authoring; [agent-failure-modes.md](../docs/agent-failure-modes.md) and [self-knowledge.md](../docs/self-knowledge.md) when diagnosing workflow failure; [working-with-agents.md](../docs/working-with-agents.md) for collaboration practices. Each read should answer a current task need.

## Project and pack routing

No stack packs or project rules are installed by this context template. Lifecycle adds reconciled rows here using each selected pack's scopes and preserves project-owned entries. A directory with no index row must be reported as unrouted; do not automatically read it. Project instructions and higher-priority host/user instructions retain precedence.

## Partial-release dependencies

The context release precedes skills/roles. These addressed references are unavailable until their assigned group ships them: the `finding-verifier` native role (S05), prepare's wave-planning reference (S06), implement's work-log reference (S07), close-epic's small-debt-register asset (S09). Do not invoke an absent role/skill or call this partial release operationally complete. Validator warnings for these exact paths remain visible until the files exist; all other missing references fail.
