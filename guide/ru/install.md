[← README](../../README.ru.md) · [English](../en/install.md) · **Русский**

# Установка, обновление, миграция, удаление

## Перед установкой

Выберите Claude Code или Codex. Используйте существующий абсолютный project root и отдельный release checkout; review files должны находиться вне обоих. `python3` ниже должен быть Python 3.11+. Выполняйте shell steps по одному и останавливайтесь при провале проверки. Сохраните свой backup существующей конфигурации; raw copy допустим только для новой `.claude/`. Не копируйте checkout root или development configuration в consumer.

## Claude Code: fresh setup

```sh
git clone https://github.com/mik2win/foureyes.git /tmp/foureyes
project=/absolute/project
test -d "$project" || exit 1
test ! -e "$project/.claude" && test ! -L "$project/.claude" || exit 1
mkdir "$project/.claude" || exit 1
rsync -a --exclude='.git' --exclude='_backlog' --exclude='.env*' --exclude='*.pem' --exclude='*.key' --exclude='secrets' --exclude='credentials' /tmp/foureyes/claude/ "$project/.claude/"
```

Откройте проект в Claude Code и запустите `/bootstrap`. Он составляет `.claude/PROJECT.md`, согласует предположения стека, устанавливает выбранные packs, создаёт commands и дополняет `CLAUDE.md`/settings. Проверьте backup и предложение keep/rollback. Для существующих `.claude/` используйте `/update-kit`, не raw copy. Local settings принадлежат проекту; staging recipe не предусматривает их замену.

## Codex: fresh setup и профиль проекта

Используйте тот же clone. Сначала preview, затем apply:

```sh
project=/absolute/project
review=/absolute/review
mkdir -p "$review"
python3 /tmp/foureyes/codex/.agents/tools/kit-lifecycle.py bootstrap --project "$project" --kit-source /tmp/foureyes/codex --plan "$review/install.json"
python3 /tmp/foureyes/codex/.agents/tools/kit-lifecycle.py bootstrap --project "$project" --kit-source /tmp/foureyes/codex --plan "$review/install.json" --apply
```

Без options устанавливаются generic rules, TEMPLATE profile и `commit`; automation остаётся OFF. Создайте `options.json` вне проекта с полным проверенным `profile` string, `git_host` (`github`, `gitlab`, `none`), опциональными `board`, `local_artifacts`, exclusions и выбранными `packs`. Профиль строится по [PROJECT.template.md](../../codex/.agents/PROJECT.template.md): замените placeholders проверенными stack, paths, domain, точными commands, audience и artifact policy. Не угадывайте test/formatter commands. Неполный профиль остаётся TEMPLATE.

Для свежего проекта добавьте `--options "$review/options.json"` в обе строки bootstrap. После минимальной установки согласуйте профиль через update ниже. `$bootstrap` — workflow entrypoint после discovery установленного skill; release CLI работает до discovery. Каждый выбранный pack требует адресных entry/assumption/rule reviews и фактических scopes. Preview выдаёт `review_hash` tokens; примите, ослабьте или пропустите конкретные decisions и повторяйте preview до устранения pending/conflicting items. Пересечение Ruby/Rails/PostgreSQL conventions требует composition review. Полные формы options и resolutions — в [lifecycle contract](../../codex/.agents/docs/kit-lifecycle.md).

## Обновление обоих providers

Claude: клонируйте новый release в свободный каталог вне проекта. Для старых установленных skills положите **только** provider payload в `.claude/.kit-incoming/`, затем запустите `/update-kit`:

```sh
rsync -a --exclude='.git' --exclude='_backlog' --exclude='.env*' --exclude='*.pem' --exclude='*.key' --exclude='secrets' --exclude='credentials' /absolute/new-release/claude/ "$project/.claude/.kit-incoming/"
```

Текущий `/update-kit /absolute/new-release/claude` выбирает этот payload; он также принимает relocated checkout или legacy root по `_kit/KIT.md`, `skills/` и именованным templates. Development `.claude/` не выбирается; неоднозначный source требует явного payload. Существующие hash-only manifests помогают установить равенство, но не предоставляют BASE bytes для content merge. Divergence без проверенного pristine baseline требует manual review. Model-driven adaptation и качество merge остаются непроверенными.

Codex: используйте установленный helper, явный новый release и проверенные options вне target:

```sh
python3 "$project/.agents/tools/kit-lifecycle.py" update --project "$project" --kit-source /absolute/new-release/codex --options "$review/options.json" --plan "$review/update.json"
python3 "$project/.agents/tools/kit-lifecycle.py" update --project "$project" --kit-source /absolute/new-release/codex --options "$review/options.json" --plan "$review/update.json" --apply
```

Manifest v2 владеет точными files/managed sections. `.agents/.kit-base/` хранит настоящие source/transformed BASE bytes; `.kit-backups/` — preimages затронутых файлов и journals; `.kit-incoming/` — staging. Same-version re-adaptation и новые updates сохраняют local scopes, project facts и excluded paths. Local-only edits сохраняются, upstream-only edits обновляются, disjoint edits могут слиться по BASE; overlaps или missing/corrupt BASE требуют review. Не заменяйте эти каталоги целиком и не удаляйте persistent state как template cleanup.

## Claude → Codex migration и coexistence

`/migrate` и `$migrate` используют реализованный deterministic CLI. Поддерживаются только project-local FourEyes и адресные adaptations; unfamiliar artifacts требуют manual conversion. Planning не выполняет source hooks, shell commands или stack probes. Исходные `.claude/` и `CLAUDE.md`, существующие Codex policy/config/hooks и unrelated files сохраняются.

```sh
python3 /tmp/foureyes/tools/migrate-kit.py --project "$project" --kit-source /tmp/foureyes --plan "$review/migration.json"
python3 /tmp/foureyes/tools/migrate-kit.py --project "$project" --kit-source /tmp/foureyes --apply --plan "$review/migration.json" --resolutions "$review/resolutions.json"
```

Для каждого preview создавайте новое свободное имя plan/report. Изучите actions, manual/unsupported outcomes и fingerprints. Не редактируйте plan ради снятия conflicts. `resolutions.json` привязывает точный plan и action hashes к проверенным keep-target, accept-proposed или точному merge content; см. [migration contract и schema](../../codex/.agents/docs/kit-migration.md). Убирайте `--resolutions` только для полностью resolved plan. Apply отклоняет changed inputs и unresolved actions до записи. Source/custom commands остаются ручными и нетронутыми; non-excluded `pr.md`/`mr.md` выбирают native operator-only bundles с обычной проверкой target collisions. Hash-only или неизвестные source versions не позволяют выдумать исторический BASE.

Оба providers могут сосуществовать. Автоматического bidirectional sync нет: последующие source/local/upstream changes требуют явного migration/update review. Unchanged repeat — no-op; target-only changes сохраняются, source-only changes обновляются, overlapping changes конфликтуют. Native [import](https://learn.chatgpt.com/docs/import) — опциональный baseline вне этого engine; после import проверьте permissions, hooks и command templates. FourEyes не предоставляет native importer adapter, восстановление BASE/ownership или интеграцию updater. Не накладывайте import на managed installation без review collisions; memories/chats, user-level setup и credentials вне FourEyes migration.

## Conflicts и recovery

При ненулевом exit остановите зависимую работу. Сохраните report и transaction id. Migration exits: 0 resolved preview/apply/recovery/no-op; 2 invalid/unsafe usage; 3 manual/conflict/stale review; 4 I/O/interruption. Lifecycle exits: 0 success/no-op; 2 preview conflicts; 3 invalid/stale/recovery input. Это разные интерфейсы.

Замените `<transaction-id>` на id из report. Выберите подходящую команду ниже; resume и rollback — альтернативы, у двух helpers разные flags:

```sh
python3 "$project/.agents/tools/migrate-kit.py" --project "$project" --resume <transaction-id>
python3 "$project/.agents/tools/migrate-kit.py" --project "$project" --rollback <transaction-id>
python3 "$project/.agents/tools/kit-lifecycle.py" resume --project "$project" --transaction <transaction-id> --apply
python3 "$project/.agents/tools/kit-lifecycle.py" rollback --project "$project" --transaction <transaction-id> --plan "$review/rollback.json"
python3 "$project/.agents/tools/kit-lifecycle.py" rollback --project "$project" --transaction <transaction-id> --plan "$review/rollback.json" --apply
```

Migration recovery записывает по retained journal без live release или нового plan. Lifecycle resume использует retained journal; rollback требует preview и идентичного plan. Pending transactions блокируют новый apply. Whole-write-set fingerprint checks отказываются перезаписывать поздние owned-file edits без частичного восстановления. Per-file replacement durable, но whole-project atomic transaction нет. Если удаление затрагивает installed recovery tools, до начала сохраните их копию вне reversed write set; package `kit_lifecycle/` должен остаться рядом.

## Cleanup и teardown

Claude: `/teardown` предлагает build-time cleanup или uninstall с backups. Проверьте точные paths и восстанавливайте только owned changes; избегайте удаления каталогов целиком при наличии local additions.

Codex: выберите cleanup одного recorded staging transaction или teardown owned installation files. Сделайте preview каждой операции, проверьте conflicts, затем apply:

```sh
python3 "$project/.agents/tools/kit-lifecycle.py" cleanup --project "$project" --transaction <transaction-id> --plan "$review/cleanup.json"
python3 "$project/.agents/tools/kit-lifecycle.py" cleanup --project "$project" --transaction <transaction-id> --plan "$review/cleanup.json" --apply
python3 "$project/.agents/tools/kit-lifecycle.py" teardown --project "$project" --plan "$review/remove.json"
python3 "$project/.agents/tools/kit-lifecycle.py" teardown --project "$project" --plan "$review/remove.json" --apply
```

Modified/project-owned/unmanifested files и outside managed prose сохраняются или дают conflict. BASE и backups остаются для recovery. Snapshot pruning — отдельный явный scope. Claude source, credentials, trust, application files, context и ADRs вне Codex teardown ownership.

## Hooks, activation и permissions

После install/migration проверьте `.agents/PROJECT.md`, root guidance/overrides, INDEX scopes, effective `.codex/config.toml` profile и legacy-setting conflicts. В новой сессии проверьте `/skills`, role selection и фактически loaded instructions. Project hooks Codex требуют trusted project layers и review точных definitions через `/hooks`; changed definitions требуют нового review. Installation не записывает trust state. [Официальное поведение hooks](https://learn.chatgpt.com/docs/hooks).

При bootstrap, migration и update скилл обычным сообщением спрашивает нужные ограничения проекта и принимает ответ в свободной форме с дополнениями. Для новой установки он предлагает запись в workspace и сеть OFF; при update — сохранить фактическую текущую policy. Опишите каталоги/файлы для чтения, записи или запрета, разрешённые/запрещённые домены, нужные сетевые чтения/изменения и другие ограничения. Скилл кратко пересказывает ответ и включает конкретную policy в reviewed plan; предложение без ответа не считается принятым. Выбор сохраняется для следующих update. «Оставить как есть» сохраняет local policy. При прямом запуске CLI тот же reviewed объект `permissions` передаётся через lifecycle `--options` либо migration preview `--options`; migration apply использует выбор из плана. См. [выбор permissions](../../codex/.agents/docs/permission-choices.md).

Варианты сети — OFF, domain allowlist либо явно выбранный unrestricted access. При включении сети активируется proxy для enforcement host rules. Намерение сетевого чтения/записи становится guidance: domain allowlist не предотвращает изменения через API, для чего нужны service-side permissions либо другой enforcing boundary. Hooks/trust, optional automation и operator-only publication/deploy остаются отдельными решениями.

Lifecycle rendering привязывает permission profile к абсолютному корню выбранного target project: вложенный native cwd сохраняет доступ к root guidance и его ограничениям. Release template остаётся portable; после clone или переноса уже установленного проекта в другой каталог либо на другую host platform выполните preview и apply lifecycle `update` по новому корню перед запуском Codex. Проверьте новый root в managed config и отсутствие устаревшего grant для прежнего пути. Пересечения с local config остаются явными conflicts; migration сохраняет existing target policy и требует review предложения отсутствующей policy.

Profile разрешает temp caches и, на macOS, read-only доступ к Command Line Tools для Apple Git. Sandboxed команды используют project-owned `.codex/gitconfig`; global home и system Git settings исключены. Пользовательские aliases, filters, includes и credential helpers не наследуются; добавляйте только проверенные secret-free project settings. Existing project Git config сохраняется. Другие toolchains и нестандартные SDK paths требуют отдельно проверенных filesystem grants; проверьте Git diff/history и effective environment filtering на target host.

Formatting/verification/board gates в `.codex/hooks/automation.json` по умолчанию OFF; их включение требует отдельных exact-command opt-ins, optional hook wiring и installed dependencies. Перед включением изучите [hook activation](../../codex/.codex/hooks/README.md). Ask-tier equivalence, source Notification/Elicitation и native fork/memory equivalents unsupported или deferred; Windows hook delivery и reinjection/notification delivery непроверены.

Instructions и role metadata не являются permission enforcement. Command-network OFF не ограничивает hosted search, connectors, MCP, browser traffic или approved escalations. Literal command rules пропускают flags/aliases/scripts/APIs (`git -C . add` не совпадает); проверьте native guard delivery и effective restrictions harmless operations на своей платформе. Успешная установка файлов не подтверждает permissions parity. [Runtime contract](../../codex/.agents/docs/codex-runtime.md), [ограничения capabilities](evidence.md).
