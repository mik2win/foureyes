![FourEyes — комплекты workflow для Claude Code и Codex](assets/banner.png)

[English](README.md) · **Русский**

# FourEyes 🤓

Локальный конвейер фич для **Claude Code и Codex**: исследование → спецификация → план → реализация → review. Каждый provider поставляет 50 core skills (49 workflows плюс `migrate`), 16 agent roles и пять опциональных паков стека. Command skills и pack skills считаются отдельно от core catalog.

Принцип четырёх глаз требует второго review для значимых изменений. FourEyes задаёт stage gates, ограниченный формат findings, профиль проекта и устойчивые планы. Установка и миграция Codex поддерживают согласование файлов и recovery; native activation и качество workflow ещё требуют проверки в вашем host.

## Выбор provider

| Provider | Установка | Вызов |
|---|---|---|
| Claude Code | Скопировать только `claude/` в новую `.claude/` проекта, затем `/bootstrap` | `/prepare`, `/implement`, `/which-skill` |
| Codex | Preview и apply `codex/` через Python 3.11+ и lifecycle CLI | `$prepare`, `$implement`, `$which-skill`; `/skills` показывает skills |

## Быстрый старт

Клонируйте в свободный каталог вне проекта. Recipe Claude отказывается работать с существующей `.claude/`; для установленных комплектов используйте [инструкции обновления](guide/ru/install.md). Выполняйте shell steps по одному и останавливайтесь при ошибке.

```sh
git clone https://github.com/mik2win/foureyes.git /tmp/foureyes
project=/absolute/project
test -d "$project" || exit 1
test ! -e "$project/.claude" && test ! -L "$project/.claude" || exit 1
mkdir "$project/.claude" || exit 1
rsync -a --exclude='.git' --exclude='_backlog' --exclude='.env*' --exclude='*.pem' --exclude='*.key' --exclude='secrets' --exclude='credentials' /tmp/foureyes/claude/ "$project/.claude/"
```

Откройте проект в Claude Code и запустите `/bootstrap`. Проверьте профиль, предположения паков, backups и предложенные изменения перед принятием.

Для Codex используйте Python 3.11+ как `python3`, тот же clone и существующий абсолютный project root. Review files должны находиться в отдельном каталоге вне проекта и release. Запустите preview, изучите его, затем выполните apply:

```sh
project=/absolute/project
review=/absolute/review
mkdir -p "$review"
python3 /tmp/foureyes/codex/.agents/tools/kit-lifecycle.py bootstrap --project "$project" --kit-source /tmp/foureyes/codex --plan "$review/install.json"
python3 /tmp/foureyes/codex/.agents/tools/kit-lifecycle.py bootstrap --project "$project" --kit-source /tmp/foureyes/codex --plan "$review/install.json" --apply
```

Минимальная установка Codex использует generic rules, TEMPLATE profile, ручной skill для черновика `commit` и automation OFF. Заполните факты проекта и review опциональных паков по [полному recipe](guide/ru/install.md), прежде чем считать профиль активным. В новой сессии Codex проверьте effective permissions, discovery skills/roles и hooks.

## С чего начать

| Задача | Claude Code | Codex |
|---|---|---|
| Новая фича | `/discover` → `/analyst` → `/prepare` → `/implement` | `$discover` → `$analyst` → `$prepare` → `$implement` |
| Небольшое ясное изменение | `/prepare` → `/implement` → `/code-review` | `$prepare` → `$implement` → `$code-review` |
| Баг | `/diagnose`, затем `/tdd` или `/test` | `$diagnose`, затем `$tdd` или `$test` |
| Незнакомая кодовая база | `/onboard` | `$onboard` |
| Выбор workflow | `/which-skill` | `$which-skill` |
| Существующий Claude project → Codex | `/migrate` с явным release | `$migrate` с явным release |

Вызов разрешает текущий этап; следующие этапы сохраняют свои gates. Из исходных 49 workflows 41 ручной, восемь допускают implicit invocation. `migrate` и command skills ручные. Codex использует metadata `allow_implicit_invocation`; live discovery и routing нужно проверить после установки.

## Возможности и ограничения

Codex kit version 1 требует Python 3.11+. Установка, update с BASE, migration, conflict detection и journal recovery используют точное владение файлами и сохраняют адаптации проекта. Успешные операции с файлами не подтверждают trusted project loading, hook delivery, agent selection, permissions parity или model quality. Изучите [ограничения runtime](codex/.agents/docs/codex-runtime.md) и [руководство установки](guide/ru/install.md).

Formatting, test и board automation в Codex по умолчанию OFF. Kit готовит commit/push/publication commands для оператора. Instructions и literal command rules не покрывают все flags, aliases, scripts, APIs и host tools; перед использованием проверьте effective sandbox и guards.

Исторические blind A/B результаты относятся **только к Claude Code**. Они включают отрицательные находки и не доказывают улучшение качества Codex. [Evidence и ограничения](guide/ru/evidence.md).

## Подробнее

| Руководство | Содержание |
|---|---|
| [Установка](guide/ru/install.md) | Fresh setup, profile, update, migration, recovery, teardown и activation |
| [Справочник](guide/ru/reference.md) | Core skills, conditional commands, packs, roles и source/installed layout |
| [Evidence](guide/ru/evidence.md) | Исторические Claude measurements и ограничения Codex |
| [Почему](guide/ru/why.md) | Устройство workflow и выбор distribution |

Оба providers могут сосуществовать в одном проекте. Source, local и upstream changes требуют явного согласования; автоматического bidirectional sync нет. Native `/import` опционален и отделён от FourEyes migration/update engine.

FourEyes использует идеи [Matt Pocock](https://github.com/mattpocock/skills) и [obra/superpowers](https://github.com/obra/superpowers). См. [CONTRIBUTING.md](CONTRIBUTING.md), справочные материалы providers в [claude/docs/](claude/docs/) и [codex/.agents/docs/](codex/.agents/docs/), [MIT License](LICENSE).
