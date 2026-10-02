![FourEyes — workflow kits for Claude Code and Codex](assets/banner.png)

**English** · [Русский](README.ru.md)

# FourEyes 🤓

A project-local feature pipeline for **Claude Code and Codex**: discovery → spec → plan → implementation → review. Each provider ships 50 core skills (49 workflows plus `migrate`), 16 agent roles and five optional stack packs. Command skills and pack skills are separate from the core catalog.

The four-eyes principle makes consequential work pass a second review. FourEyes supplies stage gates, bounded findings, project profiles and durable plans. Codex installation and migration support file reconciliation and recovery; native activation and workflow quality still need verification in your host.

## Choose a provider

| Provider | Install | Invoke |
|---|---|---|
| Claude Code | Copy only `claude/` into a fresh project `.claude/`, then `/bootstrap` | `/prepare`, `/implement`, `/which-skill` |
| Codex | Preview and apply `codex/` with Python 3.11+ and the lifecycle CLI | `$prepare`, `$implement`, `$which-skill`; `/skills` lists skills |

## Quick start

Clone into an unused location outside your project. The Claude recipe refuses an existing `.claude/`; existing installations use the [update instructions](guide/en/install.md). Run the shell steps one at a time and stop on failure.

```sh
git clone https://github.com/mik2win/foureyes.git /tmp/foureyes
project=/absolute/project
test -d "$project" || exit 1
test ! -e "$project/.claude" && test ! -L "$project/.claude" || exit 1
mkdir "$project/.claude" || exit 1
rsync -a --exclude='.git' --exclude='_backlog' --exclude='.env*' --exclude='*.pem' --exclude='*.key' --exclude='secrets' --exclude='credentials' /tmp/foureyes/claude/ "$project/.claude/"
```

Open that project in Claude Code and run `/bootstrap`. Review its profile, stack assumptions, backups and proposed changes before accepting them.

For Codex, use Python 3.11+ as `python3`, the same clone and an existing absolute project root. Put review files in a separate directory outside both project and release. Run the preview, inspect it, then run the apply line:

```sh
project=/absolute/project
review=/absolute/review
mkdir -p "$review"
python3 /tmp/foureyes/codex/.agents/tools/kit-lifecycle.py bootstrap --project "$project" --kit-source /tmp/foureyes/codex --plan "$review/install.json"
python3 /tmp/foureyes/codex/.agents/tools/kit-lifecycle.py bootstrap --project "$project" --kit-source /tmp/foureyes/codex --plan "$review/install.json" --apply
```

This minimal Codex install uses generic rules, a TEMPLATE profile, a manual `commit` draft skill and automation OFF. Complete project facts and optional pack reviews through the [full setup recipe](guide/en/install.md) before treating the profile as active. Start a new Codex session and review effective permissions, skill/role discovery and hooks.

## Where to start

| Task | Claude Code | Codex |
|---|---|---|
| New feature | `/discover` → `/analyst` → `/prepare` → `/implement` | `$discover` → `$analyst` → `$prepare` → `$implement` |
| Small clear change | `/prepare` → `/implement` → `/code-review` | `$prepare` → `$implement` → `$code-review` |
| Bug | `/diagnose`, then `/tdd` or `/test` | `$diagnose`, then `$tdd` or `$test` |
| Unfamiliar codebase | `/onboard` | `$onboard` |
| Find the right workflow | `/which-skill` | `$which-skill` |
| Existing Claude project → Codex | `/migrate` with explicit release | `$migrate` with explicit release |

An invocation authorizes its current stage; later stages retain their own gates. Among the original 49 workflows, 41 are manual and eight are eligible for implicit invocation. `migrate` and command skills are manual. Codex uses `allow_implicit_invocation` metadata; live discovery and routing must be checked after installation.

## Capabilities and limits

Codex kit version 1 requires Python 3.11+. Installation, BASE-backed update, migration, conflict detection and journal recovery support exact file ownership and preserve project adaptations. Successful file operations do not establish trusted project loading, hook delivery, agent selection, permission parity or model quality. Review the [runtime limits](codex/.agents/docs/codex-runtime.md) and [installation guide](guide/en/install.md).

Formatting, test and board automation are OFF by default in Codex. The kit drafts commit/push/publication commands for the operator. Instructions and literal command rules do not cover every flag, alias, script, API or host tool; verify effective sandbox and guards before relying on them.

Historical blind A/B results concern **Claude Code only**. They include negative findings and do not demonstrate a Codex quality uplift. [Read the evidence and limitations](guide/en/evidence.md).

## Learn more

| Guide | Contents |
|---|---|
| [Install](guide/en/install.md) | Fresh setup, profile, update, migration, recovery, teardown and activation |
| [Reference](guide/en/reference.md) | Core skills, conditional commands, packs, roles and source/installed layout |
| [Evidence](guide/en/evidence.md) | Historical Claude measurements and Codex capability limits |
| [Why](guide/en/why.md) | Workflow design and distribution choices |

Both providers can coexist in one project. Source, local and upstream changes require explicit reconciliation; there is no automatic bidirectional sync. Native `/import` is optional and separate from the FourEyes migration/update engine.

FourEyes builds on ideas popularized by [Matt Pocock](https://github.com/mattpocock/skills) and [obra/superpowers](https://github.com/obra/superpowers). See [CONTRIBUTING.md](CONTRIBUTING.md), the provider reference material in [claude/docs/](claude/docs/) and [codex/.agents/docs/](codex/.agents/docs/), and the [MIT License](LICENSE).
