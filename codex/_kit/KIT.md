# FourEyes Codex kit

kit_version: 1

A project-local workflow kit with profiles, explicitly routed rules, skills, custom agents and optional reviewed hooks. Runtime instructions live in `.agents/`, native project configuration in `.codex/`, and root AGENTS receives only a managed context block. All project facts and exact commands come from `.agents/PROJECT.md`. Markdown paths are routing metadata, not a native automatic rule loader. No global configuration or trust changes are part of installation.

## Install and update

Use the release's `.agents/tools/kit-lifecycle.py` with Python 3.11+, explicit --project and --kit-source, and reviewed options/plan outside the target. The helper previews by default, refuses collisions and pending pack decisions, then applies the identical --plan with --apply inside the authorized task. Read [the lifecycle contract](../.agents/docs/kit-lifecycle.md) for options, byte BASE, ownership and recovery. Bootstrap reconciles facts/domain/commands/artifact policy and packs before writing; an existing manifest uses update mode for newer or same-version re-adaptation. Do not copy the release over a working installation.

| Source | Installed behavior |
|---|---|
| .agents/skills/migrate | `$migrate` calls the migration helper: reviewed project-only Claude → Codex conversion and guarded recovery; 49 original core workflows + this additional adapter, commands/packs separate |
| .agents/skills, docs, schemas, tools | Exact owned runtime files; core skill identities remain stable |
| .agents/rules/_generic and INDEX.md | Generic rules plus a managed reading index; project rows remain |
| .codex/agents, hooks, hooks.json, rules | Installed with local dependencies; effective native activation requires review |
| .agents/PROJECT.template.md | Reviewed project-owned PROJECT.md; missing facts stay TEMPLATE |
| .codex/config.template.toml | Managed config block bound to the selected project root and host toolchain; outside settings survive or conflict explicitly |
| .codex/gitconfig | Project-owned sandbox Git settings; home/system settings are not inherited |
| AGENTS.snippet.md | Managed root AGENTS block; existing policy and overrides survive |
| templates/commands/commit, pr, mr | Conditional manual skills: commit always, pr for github, mr for gitlab |
| rules-library | Explicit selected/reconciled pack rules, skills, accepted entry guidance and actual INDEX scopes |

Commit drafts text and commands only. PR/MR preparation prints push/publication commands for the operator; it never publishes through a CLI or MCP. VCS policy stays suggest-only. Board helper is conditional on accepted board use; automation remains OFF until separately reviewed exact commands/event wiring. No project toolchain installation, guessed formatter or automatic test run.

## Persistent state and cleanup

The manifest distinguishes exact kit ownership from project facts, mixed sections and intentional exclusions. Source/transformed BASE bytes live in .agents/.kit-base; hashes alone cannot merge content. Preimages/journals live in .agents/.kit-backups; explicit release staging lives in .agents/.kit-incoming. Build-time assets remain in that recorded staging until accepted cleanup; installed helpers, BASE and snapshots persist. Cleanup and teardown operate from ownership ledgers and concrete previews, never whole directories. Modified/user-owned content survives or gets an explicit conflict.

Read [pack metadata and selection](rules-library/PACKS.md) only when considering stack packs. Entry indexes are build-time route inputs, not nested/root AGENTS replacements. Runtime/model discovery, permission and hook delivery must be verified in the actual host; parsing files is not proof of activation.

Use [project-local migration](../.agents/docs/kit-migration.md) for an existing Claude adaptation. The deterministic helper preserves source and targets, requires reviewed actions and retains recovery state; installation does not establish operational activation.

## Catalog and provider boundary

The source core catalog contains 50 skills: 49 original workflows plus manual `migrate`. Command templates and selected pack skills are separate. Sixteen role definitions and five packs ship per provider; actual installed totals depend on selection, exclusions and project additions. Use only this provider payload, never the checkout root or development configuration. Claude slash commands and Codex dollar mentions are distinct invocation surfaces.

Claude and Codex may coexist, but source/local/upstream changes need explicit reconciliation; there is no automatic bidirectional sync. Native import is optional and outside the FourEyes updater: it supplies no kit BASE/ownership reconstruction. Existing hash-only source state does not provide content for a three-way merge.

Installed files are not proof of native activation or workflow quality. Codex kit version 1 requires Python 3.11+; the observed runtime baseline is codex-cli 0.160.0 on macOS, with Claude Code 2.1.268 present. Trusted effective project loading, hook review/delivery, role selection/inheritance/results and skill discovery/routing remain unverified. Instructions and literal command rules do not establish universal permission enforcement. Codex automation stays OFF pending separate exact-command opt-ins. Tool whitelist, turn-cap, native memory/fork and ask-tier equivalents are not claimed; native import adaptation is deferred.
