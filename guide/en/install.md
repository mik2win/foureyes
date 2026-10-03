[← README](../../README.md) · **English** · [Русский](../ru/install.md)

# Install, update, migrate, remove

## Before installation

Choose Claude Code or Codex. Use an existing absolute project root and a disjoint release checkout; review files belong outside both. `python3` below must be Python 3.11+. Execute shell steps individually and stop on a failed check. Keep your own backup of existing configuration; raw copying is only for a fresh `.claude/`. Never copy the checkout root or development configuration into a consumer.

## Claude Code: fresh setup

```sh
git clone https://github.com/mik2win/foureyes.git /tmp/foureyes
project=/absolute/project
test -d "$project" || exit 1
test ! -e "$project/.claude" && test ! -L "$project/.claude" || exit 1
mkdir "$project/.claude" || exit 1
rsync -a --exclude='.git' --exclude='_backlog' --exclude='.env*' --exclude='*.pem' --exclude='*.key' --exclude='secrets' --exclude='credentials' /tmp/foureyes/claude/ "$project/.claude/"
```

Open the project in Claude Code and run `/bootstrap`. It drafts `.claude/PROJECT.md`, reconciles stack assumptions, installs selected packs, creates commands and patches `CLAUDE.md`/settings. Read the backup and keep/rollback proposal. Existing `.claude/` installations use `/update-kit`, not this copy recipe. Local settings are project-owned; the staging recipe does not intentionally replace them.

## Codex: fresh setup and project profile

Use the same clone. Run preview before apply:

```sh
project=/absolute/project
review=/absolute/review
mkdir -p "$review"
python3 /tmp/foureyes/codex/.agents/tools/kit-lifecycle.py bootstrap --project "$project" --kit-source /tmp/foureyes/codex --plan "$review/install.json"
python3 /tmp/foureyes/codex/.agents/tools/kit-lifecycle.py bootstrap --project "$project" --kit-source /tmp/foureyes/codex --plan "$review/install.json" --apply
```

Without options this installs generic rules, a TEMPLATE profile and `commit`; automation stays OFF. Prepare `options.json` outside the project with a complete reviewed `profile` string, `git_host` (`github`, `gitlab`, `none`), optional `board`, `local_artifacts`, exclusions and selected `packs`. The profile comes from [PROJECT.template.md](../../codex/.agents/PROJECT.template.md): replace placeholders with verified stack, paths, domain, exact commands, audience and artifact policy. No guessed test/formatter commands. An incomplete profile remains TEMPLATE.

For a fresh project, add `--options "$review/options.json"` to both bootstrap lines. After a minimal installation, use the update lines below to reconcile the profile. `$bootstrap` is the workflow entrypoint once the installed skill is discovered; the release CLI works before discovery. Each selected pack requires addressed entry/assumption/rule reviews and actual scopes. Preview exposes `review_hash` tokens; accept, relax or skip concrete decisions and preview again until no pending/conflicting items remain. Overlapping Ruby/Rails/PostgreSQL conventions require composition review. Complete option and resolution shapes are in the [lifecycle contract](../../codex/.agents/docs/kit-lifecycle.md).

## Update either provider

Claude: clone a newer release into an unused outside-project directory. For older installed skills, stage **only** the provider payload into `.claude/.kit-incoming/`, then run `/update-kit`:

```sh
rsync -a --exclude='.git' --exclude='_backlog' --exclude='.env*' --exclude='*.pem' --exclude='*.key' --exclude='secrets' --exclude='credentials' /absolute/new-release/claude/ "$project/.claude/.kit-incoming/"
```

Current `/update-kit /absolute/new-release/claude` selects that payload; it also accepts a relocated checkout or a legacy root identified by `_kit/KIT.md`, `skills/` and named templates. It never selects development `.claude/`; ambiguous sources need an explicit payload. Existing hash-only manifests can classify equality but do not supply BASE bytes for content merge. Divergence with no verified pristine baseline requires manual review. Model-driven adaptation and merge quality remain unverified.

Codex: use the installed helper and an explicit new release, with reviewed options outside the target:

```sh
python3 "$project/.agents/tools/kit-lifecycle.py" update --project "$project" --kit-source /absolute/new-release/codex --options "$review/options.json" --plan "$review/update.json"
python3 "$project/.agents/tools/kit-lifecycle.py" update --project "$project" --kit-source /absolute/new-release/codex --options "$review/options.json" --plan "$review/update.json" --apply
```

Manifest v2 owns exact files/managed sections. `.agents/.kit-base/` retains real source/transformed BASE bytes; `.kit-backups/` retains touched preimages and journals; `.kit-incoming/` retains staging. Same-version re-adaptation and newer updates preserve local scopes, project facts and excluded paths. Local-only edits survive, upstream-only edits advance and disjoint edits can merge from BASE; overlaps or missing/corrupt BASE require review. Never replace these directories wholesale or delete persistent state as template cleanup.

## Claude → Codex migration and coexistence

`/migrate` and `$migrate` use the implemented deterministic CLI. Only project-local FourEyes plus addressed adaptations are supported; unfamiliar artifacts need manual conversion. Planning executes no source hooks, shell commands or stack probes. Original `.claude/` and `CLAUDE.md`, existing Codex policy/config/hooks and unrelated files are preserved.

```sh
python3 /tmp/foureyes/tools/migrate-kit.py --project "$project" --kit-source /tmp/foureyes --plan "$review/migration.json"
python3 /tmp/foureyes/tools/migrate-kit.py --project "$project" --kit-source /tmp/foureyes --apply --plan "$review/migration.json" --resolutions "$review/resolutions.json"
```

Create a new unused plan/report filename for each preview. Read the actions, manual/unsupported outcomes and fingerprints. Do not edit the plan to dismiss conflicts. `resolutions.json` binds the exact plan and each action hash to reviewed keep-target, accept-proposed or exact merge content; see the [migration contract and schema](../../codex/.agents/docs/kit-migration.md). Omit `--resolutions` only when the plan is fully resolved. Apply rejects changed inputs and unresolved actions before writes. Source/custom commands remain manual and untouched; non-excluded `pr.md`/`mr.md` select native operator-only bundles, with normal target collision checks. Hash-only or unknown source versions cannot manufacture historical BASE.

Both providers can coexist. There is no automatic bidirectional sync: subsequent source/local/upstream changes need explicit migration/update review. An unchanged repeat is a no-op; target-only changes survive, source-only changes advance and overlapping changes conflict. Native [import](https://learn.chatgpt.com/docs/import) is an optional baseline outside this engine; review permissions, hooks and command templates after import. FourEyes provides no native importer adapter, BASE/ownership reconstruction or updater integration. Do not layer an import over a managed installation without reviewing resulting collisions; memories/chats, user-level setup and credentials are outside FourEyes migration.

## Conflicts and recovery

Stop dependent work on a nonzero exit. Preserve the report and transaction id. Migration exits: 0 resolved preview/apply/recovery/no-op; 2 invalid/unsafe usage; 3 manual/conflict/stale review; 4 I/O/interruption. Lifecycle exits: 0 success/no-op; 2 preview conflicts; 3 invalid/stale/recovery input. These are different interfaces.

Replace `<transaction-id>` with the reported id. Select the relevant command below; resume and rollback are alternatives, and the two helpers use different flags:

```sh
python3 "$project/.agents/tools/migrate-kit.py" --project "$project" --resume <transaction-id>
python3 "$project/.agents/tools/migrate-kit.py" --project "$project" --rollback <transaction-id>
python3 "$project/.agents/tools/kit-lifecycle.py" resume --project "$project" --transaction <transaction-id> --apply
python3 "$project/.agents/tools/kit-lifecycle.py" rollback --project "$project" --transaction <transaction-id> --plan "$review/rollback.json"
python3 "$project/.agents/tools/kit-lifecycle.py" rollback --project "$project" --transaction <transaction-id> --plan "$review/rollback.json" --apply
```

Migration recovery mutates from the retained journal and needs no live release or new plan. Lifecycle resume uses the retained journal; rollback needs preview plus the identical plan. Pending transactions block a new apply. Whole-write-set fingerprint checks refuse later owned-file edits without partial restoration. Per-file replacement is durable, not a whole-project atomic transaction. If removal includes installed recovery tools, retain a copy of those tools outside the reversed write set before starting; keep its `kit_lifecycle/` package beside it.

## Cleanup and teardown

Claude: `/teardown` offers build-time cleanup or uninstall with backups. Review exact paths and restore only owned changes; avoid blanket directory deletion when local additions exist.

Codex: choose cleanup of one recorded staging transaction or teardown of owned installation files. Preview each operation, review conflicts, then apply:

```sh
python3 "$project/.agents/tools/kit-lifecycle.py" cleanup --project "$project" --transaction <transaction-id> --plan "$review/cleanup.json"
python3 "$project/.agents/tools/kit-lifecycle.py" cleanup --project "$project" --transaction <transaction-id> --plan "$review/cleanup.json" --apply
python3 "$project/.agents/tools/kit-lifecycle.py" teardown --project "$project" --plan "$review/remove.json"
python3 "$project/.agents/tools/kit-lifecycle.py" teardown --project "$project" --plan "$review/remove.json" --apply
```

Modified/project-owned/unmanifested files and outside managed prose survive or cause a conflict. BASE and backups persist for recovery. Snapshot pruning is a separate explicit scope. Claude source, credentials, trust, application files, context and ADRs are outside Codex teardown ownership.

## Hooks, activation and permissions

After install/migration, review `.agents/PROJECT.md`, root guidance/overrides, INDEX scopes, effective `.codex/config.toml` profile and legacy-setting conflicts. Start a new session and check `/skills`, role selection and actual loaded instructions. Codex project hooks require trusted project layers and review of exact definitions through `/hooks`; changed definitions need review again. Installation writes no trust state. [Official hook behavior](https://learn.chatgpt.com/docs/hooks).

During bootstrap, migration and update, the skill asks in ordinary chat text which restrictions the project needs and accepts a free-text reply with additions. Fresh setup proposes workspace writes and network OFF; updates propose retaining actual current policy. Describe directories/files to read, write or deny, allowed/denied domains, intended remote reads/mutations and other restrictions. The skill summarizes the answer and includes concrete policy in the reviewed plan; an unanswered proposal is not accepted. Choices persist for subsequent updates. “Keep current” preserves local policy. CLI callers can supply the same reviewed `permissions` object through lifecycle `--options` or migration preview `--options`; migration apply uses the choices in its plan. See [permission choices](../../codex/.agents/docs/permission-choices.md).

Network options are OFF, a domain allowlist or explicit unrestricted access. Network-on choices enable the proxy that enforces host rules. Remote read/write intent becomes guidance; a domain allowlist does not prevent API mutations, which need service-side permissions or another enforcing boundary. Hooks/trust, optional automation and operator-only publication/deploy are separate decisions.

Lifecycle rendering binds the permission profile to the absolute target project root, allowing nested native working directories to retain root guidance and its restrictions. The release template stays portable; after cloning or moving an already installed project to another location or host platform, preview and apply lifecycle `update` at the new root before starting Codex. Check that the managed config contains the new root and no stale grant to the old location. Existing local config overlaps remain explicit conflicts; migration preserves existing target policy and requires review of a missing policy proposal.

The profile allows temp caches and, on macOS, read-only Command Line Tools access for Apple Git. Sandboxed commands use the project-owned `.codex/gitconfig`, with global home and system Git settings excluded. User aliases, filters, includes and credential helpers are not inherited; add only reviewed secret-free project settings. Existing project Git configuration is preserved. Other toolchains and nonstandard SDK locations require separately reviewed filesystem grants; verify Git diff/history and effective environment filtering on the target host.

Formatting/verification/board gates in `.codex/hooks/automation.json` are OFF by default; enabling them requires separate exact-command opt-ins and optional hook wiring, plus installed dependencies. Review [hook activation](../../codex/.codex/hooks/README.md) before enabling automation. Ask-tier equivalence, source Notification/Elicitation and native fork/memory equivalents are unsupported or deferred; Windows hook delivery and reinjection/notification delivery remain unverified.

Instructions and role metadata are not permission enforcement. Command-network OFF does not constrain hosted search, connectors, MCP, browser traffic or approved escalations. Literal command rules miss flags/aliases/scripts/APIs (`git -C . add` is unmatched); verify native guard delivery and effective restrictions with harmless operations on your actual platform. Successful file installation is not permission parity. [Runtime contract](../../codex/.agents/docs/codex-runtime.md), [capability limits](evidence.md).
