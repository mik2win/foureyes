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
| .codex/config.template.toml | Managed config block with overlap conflicts; outside settings survive |
| AGENTS.snippet.md | Managed root AGENTS block; existing policy and overrides survive |
| templates/commands/commit, pr, mr | Conditional manual skills: commit always, pr for github, mr for gitlab |
| rules-library | Explicit selected/reconciled pack rules, skills, accepted entry guidance and actual INDEX scopes |

Commit drafts text and commands only. PR/MR preparation prints push/publication commands for the operator; it never publishes through a CLI or MCP. VCS policy stays suggest-only. Board helper is conditional on accepted board use; automation remains OFF until separately reviewed exact commands/event wiring. No project toolchain installation, guessed formatter or automatic test run.

## Persistent state and cleanup

The manifest distinguishes exact kit ownership from project facts, mixed sections and intentional exclusions. Source/transformed BASE bytes live in .agents/.kit-base; hashes alone cannot merge content. Preimages/journals live in .agents/.kit-backups; explicit release staging lives in .agents/.kit-incoming. Build-time assets remain in that recorded staging until accepted cleanup; installed helpers, BASE and snapshots persist. Cleanup and teardown operate from ownership ledgers and concrete previews, never whole directories. Modified/user-owned content survives or gets an explicit conflict.

Read [pack metadata and selection](rules-library/PACKS.md) only when considering stack packs. Entry indexes are build-time route inputs, not nested/root AGENTS replacements. Runtime/model discovery, permission and hook delivery must be verified in the actual host; parsing files is not proof of activation.

Use [project-local migration](../.agents/docs/kit-migration.md) for an existing Claude adaptation. The deterministic helper preserves source and targets, requires reviewed actions and retains recovery state; installation does not establish operational activation.
