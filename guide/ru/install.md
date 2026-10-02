[← README](../../README.ru.md) · [English](../en/install.md) · **Русский**

# Установка, обновление, удаление

<a id="integrate"></a>

## Интеграция в новый проект

> **Только первая установка.** Сырое копирование ниже — для проекта, который **ещё не** забутстраплен. Чтобы подтянуть *более новую* версию кита в уже забутстрапленный проект, **не** копируйте руками — используйте **`/update-kit`** (см. [Обновление кита](#update-kit)); он сохраняет ваши адаптации.

Шаги 1–4 запускайте откуда угодно, **кроме** каталога `<project>`, заменив `<project>` на путь к вашему проекту. Клон репозитория уже есть? Укажите его путь в шаге 3 и пропустите шаги 1 и 4.

```bash
# 1. Склонируйте кит во временное место — НЕ внутрь проекта
git clone https://github.com/mik2win/foureyes.git /tmp/foureyes

# 2. (существующий проект) забэкапьте всё, что кит может перезаписать, чтобы полностью восстановиться потом
[ -e <project>/.claude ]   && cp -r <project>/.claude <project>/.claude.bak
[ -f <project>/CLAUDE.md ] && cp <project>/CLAUDE.md <project>/CLAUDE.md.bak

# 3. Скопируйте содержимое кита в .claude/ проекта (пропустив git и инфраструктуру репозитория)
rsync -a /tmp/foureyes/claude/ <project>/.claude/

# 4. Удалите клон — кит теперь живёт в вашем проекте
rm -rf /tmp/foureyes
```

Откатить всё до этого момента: `rm -rf <project>/.claude && mv <project>/.claude.bak <project>/.claude`, плюс `mv <project>/CLAUDE.md.bak <project>/CLAUDE.md`, если бэкапили.

5. Откройте проект в Claude Code и запустите **`/bootstrap`**. Он:
   - забэкапит файлы, которые собирается менять, затем определит пустой это проект или существующий и просканирует стек;
   - составит черновик `.claude/PROJECT.md` (спросив у вас домен и всё неоднозначное);
   - выберет паки правил из `_kit/rules-library/`, подходящие стеку;
   - на существующей кодовой базе **согласует** допущения каждого пака с реальным кодом и спросит, как разрешать расхождения (принять / ослабить / пропустить);
   - сгенерирует `.claude/rules/`, `settings.json`, git-команды и подключит `CLAUDE.md`;
   - спросит **оставить или откатить**, затем **приберёт** `_kit/` и `*.template.*`.
6. Дымовой тест: запустите `/analyst` (он интервьюирует исходя из домена в профиле) и команду `test` из профиля. На существующем проекте посмотрите ещё `git diff` по `CLAUDE.md` и `.gitignore` — `/bootstrap` вливает в них блок, а не переписывает файл, и именно это слияние стоит прочитать своими глазами.

<a id="update-kit"></a>

## Обновление кита

Когда выходит более новая версия кита и вы хотите её в проекте, который **уже забутстраплен** — не теряя адаптированных навыков, вашего `PROJECT.md`, `CONTEXT.md`, ADR или бэклога — используйте **`/update-kit`** вместо повторного копирования:

```bash
# 1. Склонируйте новую версию во временное место
git clone https://github.com/mik2win/foureyes.git /tmp/foureyes

# 2. Положите её в staging-папку внутри проекта (пропустив git и инфраструктуру репозитория)
rsync -a /tmp/foureyes/claude/ <project>/.claude/.kit-incoming/

# 3. Удалите клон
rm -rf /tmp/foureyes
```
Для старой установленной версии `/update-kit` подготовьте staging из `<checkout>/claude/`, как выше, и запустите её без аргументов. Передача всего нового checkout старому skill скопирует инфраструктуру репозитория. Обновлённый skill принимает явный `<checkout>/claude/`, выбирает `claude/` из нового checkout и поддерживает старый checkout root с `claude/_kit/KIT.md`, `skills/` и указанными templates. Development `.claude/` никогда не выбирается; неоднозначный source требует явного пути к payload.

Затем откройте проект в Claude Code и запустите **`/update-kit`** (или `/update-kit <путь-к-новому-киту>`, и он сам подготовит staging). За один проход он:
- читает `.claude/.kit-manifest.json` (базовую линию установки) и делает **3-way merge** — BASE (что отгрузил кит) vs MINE (ваш файл) vs THEIRS (новая версия), поэтому нетронутые файлы обновляются молча, а вас спрашивают **только на реальных конфликтах** (взять новое / оставить своё / слить); BASE — всегда файл в том виде, в каком его отгрузил кит, поэтому адаптированный файл остаётся вашим, пока кит его не изменит, а намеренно удалённый файл кита можно **исключить** навсегда, чтобы он не возвращался при каждом обновлении;
- **никогда не трогает** файлы, принадлежащие проекту (`PROJECT.md`, `CONTEXT.md`, `docs/adr/`, бэклог и созданные вами навыки) — их нет в исходниках кита, поэтому merge до них не дотягивается;
- **переадаптирует на месте** (без отдельного `/bootstrap`): перегенерирует `settings.json`, `guard-bash.sh`, блоки в `CLAUDE.md`/`.gitignore` и заново согласует паки правил с новой версией;
- сначала бэкапит и спрашивает **оставить или откатить**, затем пишет свежий манифест.

Детекция основана на хешах, поэтому работает даже когда `.claude/` в `.gitignore` (git не используется). *Легаси*-проект без манифеста один раз откатывается к более шумному 2-way diff, а затем получает манифест, чтобы будущие обновления были тихими.

## Удаление кита

Запустите **`/teardown`** и выберите охват:
- **Убрать остатки** — удалить build-time-материал (`_kit/`, `*.template.*`, `CLAUDE.snippet.md`, старые снапшоты `.bootstrap-backup/`), оставив рабочую конфигурацию.
- **Удалить полностью** — восстановить проект в состояние до кита из бэкапа `.claude.bak/` / `CLAUDE.md.bak` (или, под git, `git checkout -- .claude CLAUDE.md && git clean -fd .claude`).

Bootstrap обратим и сам по себе: он бэкапит перед записью и в конце спрашивает **оставить или откатить**, поэтому отклонённый прогон не оставляет следов.

## Установка и lifecycle Codex

Используйте явный release `codex/` и Python 3.11+; не копируйте его поверх существующих `.agents/` или `.codex/`. `$bootstrap` согласует факты проекта, packs и scopes, `$update-kit` обновляет kit или повторно адаптирует ту же версию, `$teardown` показывает preview cleanup/removal либо rollback одной transaction. [Lifecycle contract](../../codex/.agents/docs/kit-lifecycle.md) задаёт reviewed JSON options и plans, ownership, настоящие BASE bytes и recovery.

```sh
python3.11 /release/codex/.agents/tools/kit-lifecycle.py bootstrap --project /project --kit-source /release/codex --options /review/options.json --plan /review/install.json
# После review конкретного плана в рамках разрешённой установки:
python3.11 /release/codex/.agents/tools/kit-lifecycle.py bootstrap --project /project --kit-source /release/codex --options /review/options.json --plan /review/install.json --apply
```

Установленные helpers находятся в `.agents/tools/`; update требует явный новый release, а lint, hooks, cleanup, teardown и journal recovery не зависят от source checkout. `lint-refs.py --provider codex --project /project` проверяет Codex-only instructions; auto проверяет обоих providers. Manifest v2 сохраняет pristine source/transformed BASE content и точное ownership. Existing profiles, scopes, текст вне managed blocks и user settings сохраняются; collisions и неоднозначные merges блокируют apply. Commit всегда составляет только текст и command; PR/MR skills устанавливаются условно по согласованному Git host, push/publication выполняет оператор. Native discovery, effective permissions и hook activation требуют отдельного runtime review; установка не меняет trust storage.
