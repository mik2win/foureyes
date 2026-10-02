[← README](../../README.md) · **English** · [Русский](../ru/why.md)

# Why FourEyes looks like this

## The discipline layer

FourEyes connects workflow stages with explicit input/output gates. The profile carries facts; skills carry procedures; plans carry scope and resume state. Bounded findings attach evidence, severity and concrete harm, so the reviewer can assess the result without reading an unbounded transcript.

The provider reference material explains [agent failure modes](../../claude/docs/agent-failure-modes.md), [decision craft](../../claude/docs/decision-craft.md), [working with agents](../../claude/docs/working-with-agents.md) and [claims about code](../../claude/docs/claims-audit-patterns.md). Equivalent workflow references also ship in [Codex docs](../../codex/.agents/docs/). These are design contracts; their presence does not demonstrate native activation or a quality improvement.

## Workflow and project adaptation

`discover` → `analyst` → `prepare` → `implement` gives each stage an addressed artifact. Review and tests assess the implementation; a missing gate stays open. `PROJECT.md` supplies stack, paths, exact commands, domain and artifact policy so generic skills can serve different projects. Stack packs are explicitly selected and reconciled against actual conventions.

Durable plans, deviation reports, handoffs and `retro` support long work and repeated learning. Delegation briefs name scope, required rubrics and output contracts. Independent review requires collected independent results; multiple labels or a parent reviewing its own work do not supply that evidence.

## Distribution model

Each provider has its own project-local payload. Claude copies `claude/` into `.claude/` for fresh setup, then `/bootstrap` adapts it. Codex installs declared `.agents/` and `.codex/` files and a managed AGENTS block through a deterministic Python lifecycle. Installed helpers work without a source checkout; updates need an explicit new release. [Install and update](install.md).

| Contract | Claude Code | Codex |
|---|---|---|
| Invocation | `/name` | `$name` or `/skills` |
| Project facts | `.claude/PROJECT.md` | `.agents/PROJECT.md` |
| Markdown rules | Native scoped rules | Explicit AGENTS/INDEX routing |
| Roles | Markdown agent definitions | TOML roles; host selection must be verified |
| Runtime policy | Settings and hooks | Permission profiles, command rules and reviewed hooks |
| Review format | Output style | Explicitly read output contract |

Copy-in allows project ownership and adaptations. Exact manifests and retained BASE bytes make reconciliation possible; missing BASE remains a manual decision. It also makes lifecycle boundaries visible: no whole-repository copy, no automatic home/trust import and no automatic bidirectional sync between providers.

## What the evidence can support

Historical [Claude A/B evidence](evidence.md) includes negative findings about the always-on tier and implicit activation. It does not measure Codex. Codex file lifecycle/migration support and native interface syntax do not establish model-quality uplift, operational parity or all-platform enforcement. Review actual activation and permissions before relying on runtime behavior.

## Lineage and license

FourEyes builds on ideas popularized by [Matt Pocock's skills](https://github.com/mattpocock/skills) and [obra/superpowers](https://github.com/obra/superpowers): one-question interviews, living domain language, deep-module design and a discover→ship methodology. FourEyes adds bounded multi-agent findings, durable stage contracts and a project-adaptive distribution. Method is borrowed, not text. Both upstreams and FourEyes use the [MIT License](../../LICENSE).
