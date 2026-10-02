[← README](../../README.ru.md) · [English](../en/reference.md) · **Русский**

# Справочник FourEyes

## Providers и invocation

Каждый provider поставляет **50 core skills**, **16 roles** и **пять packs**. Core — это 49 workflows плюс `migrate`; conditional command skills и pack skills считаются отдельно. Claude Code вызывает `/name` (в copy-paste prompt команда должна быть первой). Codex вызывает `$name` или использует `/skills`. Slash notation ниже относится к Claude; в Codex используйте то же имя с `$`. [Официальный Codex invocation](https://learn.chatgpt.com/docs/build-skills).

Среди исходных workflows 41 ручной, восемь implicit eligible: `bootstrap`, `close-epic`, `diagnose`, `epic-status`, `grill`, `preflight`, `triage`, `which-skill`. Claude использует `disable-model-invocation`; Codex — `agents/openai.yaml` → `policy.allow_implicit_invocation`. `migrate` и все command skills ручные. Eligibility — metadata, не доказательство live discovery или автоматического исполнения. Invocation skill не разрешает следующие stages или publication.

## Core skills

| Группа | Имена |
|---|---|
| Исследование и планирование | `idea`, `discover`, `analyst`, `prepare`, `grill`, `grill-with-docs`, `spike`, `prototype`, `select-tech`, `prompt-master` |
| Реализация и проверка | `implement`, `scaffold`, `tdd`, `test`, `test-spec`, `diagnose`, `code-review`, `refactor`, `audit-quality`, `audit-security`, `perf` |
| Архитектура и знания | `onboard`, `api-design`, `threat-model`, `domain-model`, `codebase-design`, `arch-health`, `decompose`, `revisit`, `distill`, `clean-mvp`, `writing-skills` |
| Операции и routing | `deps`, `rollout`, `deploy`, `preflight`, `incident`, `retro`, `handoff`, `sweep`, `to-prd`, `to-issues`, `triage`, `epic-status`, `close-epic`, `which-skill` |
| Lifecycle и migration | `bootstrap`, `update-kit`, `teardown`, `migrate` |

Исходные workflow bodies находятся в [Claude skills](../../claude/skills/) и [Codex skills](../../codex/.agents/skills/); installed paths — `.claude/skills/<name>/` и `.agents/skills/<name>/`. Companions остаются в каталоге skill.

## Conditional command skills

| Имя | Установка | Поведение |
|---|---|---|
| `commit` | Всегда | Черновик English message и commands; оператор делает stage/commit |
| `pr` | Проверенный GitHub host; migration также обнаруживает non-excluded source `pr.md` | Подготовка PR text и предложение push/publication |
| `mr` | Проверенный GitLab host; migration также обнаруживает non-excluded source `mr.md` | Подготовка MR text и предложение push/publication |

Claude устанавливает command templates в `.claude/commands/{commit,pr,mr}.md`; Codex — целые skill bundles в `.agents/skills/<name>/`. Custom source command behavior сохраняется для manual review, никогда не исполняется автоматически и не становится permissions. [Claude templates](../../claude/_kit/templates/), [Codex bundles](../../codex/_kit/templates/commands/).

## Паки стека

Выбранные packs устанавливаются после согласования assumptions, conventions и scopes. Python и React/TS содержат rules без pack skills. Codex использует namespaced identities для сохранения всех вариантов; имена Claude packs сохраняют source identities, а overlapping destinations требуют явного выбора. Pack catalogs — [Claude PACKS.md](../../claude/_kit/rules-library/PACKS.md) и [Codex PACKS.md](../../codex/_kit/rules-library/PACKS.md).

| Pack | Имена Claude pack skills | Имена Codex pack skills |
|---|---|---|
| python | Только rules | Только rules |
| react-ts | Только rules | Только rules |
| postgres | `pg-checklist`, `postgres-reference` | `postgres-pg-checklist`, `postgres-postgres-reference` |
| ruby | `code-review`, `create-migration`, `create-service`, `llm-agent-reference`, `performance-audit`, `pg-checklist`, `rails-reference`, `rspec-reference`, `ruby-conventions-reference`, `ruby-idioms`, `security-audit`, `write-tests` | `ruby-code-review`, `ruby-create-migration`, `ruby-create-service`, `ruby-llm-agent-reference`, `ruby-performance-audit`, `ruby-pg-checklist`, `ruby-rails-reference`, `ruby-rspec-reference`, `ruby-ruby-conventions-reference`, `ruby-ruby-idioms`, `ruby-security-audit`, `ruby-write-tests` |
| rails | `code-review`, `rails-conventions-reference`, `rspec-reference`, `ui-ux-reference`, `write-tests` | `rails-code-review`, `rails-rails-conventions-reference`, `rails-rspec-reference`, `rails-ui-ux-reference`, `rails-write-tests` |

Packs добавляют 19 Codex skills (2 PostgreSQL, 12 Ruby, 5 Rails). Установка с commit+pr без pack skills содержит 52; со всеми pack skills — 71. Project skills или другой набор commands изменяют итог. Install review сохраняет scopes/exclusions и разрешает Ruby/Rails/PostgreSQL collisions; copy order не выбирает policy. Packs — templates, не измеренное улучшение model quality.

## Agent roles

| Имя | Назначение |
|---|---|
| `arch-tracer` | Трассировка зависимостей и границ |
| `backlog-researcher` | Исследование scope бэклога |
| `code-reviewer` | Review корректности и сопровождения кода |
| `completeness-critic` | Поиск непокрытых случаев и обязательств |
| `deep-analyzer` | Анализ ограниченного технического вопроса |
| `docs-writer` | Написание адресной документации |
| `finding-verifier` | Проверка обоснованности findings |
| `idea-skeptic` | Критика идеи до планирования |
| `parallel-reviewer` | Review границ параллельной работы |
| `performance-analyzer` | Исследование измеренной performance |
| `plan-challenger` | Критика implementation plans |
| `plan-verifier` | Проверка выполнения plan |
| `quality-auditor` | Аудит архитектурного качества |
| `security-reviewer` | Review security boundaries |
| `test-gap-finder` | Поиск пробелов test coverage |
| `test-writer` | Написание tests в назначенном scope |

Claude definitions находятся в `.claude/agents/*.md`; bootstrap может убрать нерелевантные roles. Codex устанавливает `.codex/agents/*.toml` без kit overrides model/effort. Actual selection, inheritance и result collection нужно наблюдать в host. Task label не выбирает TOML. Без supported selector [dispatch contract](../../codex/.agents/docs/agent-dispatch.md) задаёт явно обозначенный fallback с полными instructions; independent-review gates требуют независимых results. Tool metadata и read-only brief не доказывают sandbox isolation.

## Рекомендуемые потоки

| Ситуация | Workflow names (используйте `/` или `$`) |
|---|---|
| Фича | `discover` → `analyst` → `prepare` → `implement` → `code-review` + `test` |
| Риск до вложений | `spike`, `prototype`, `select-tech` |
| Согласование spec или plan | `grill`, `grill-with-docs`, `domain-model` |
| Широкое исследование | `prompt-master` → cards → `prepare` для каждой card |
| Параллельные волны | `prepare` → ограниченные `implement` work → `epic-status` |
| Завершение и подготовка release | `close-epic` → `preflight`; публикует оператор |
| Уроки эксплуатации | `incident`, `handoff`, `retro` |

Plans остаются устойчивым источником scope/resume state. Findings имеют ограниченный формат evidence и severity; missing dependencies или unverified acceptance оставляют gates открытыми. Storage policy артефактов проекта записывается в PROJECT, не в generic skills.

## Rules, hooks и reference material

Claude использует native scoped Markdown rules и `output-styles/review.md`. Codex явно маршрутизирует `.agents/rules/INDEX.md`; Markdown `paths:` — routing metadata, не native loader. Формат Codex review — явно читаемый [output contract](../../codex/.agents/docs/review-output.md). Native `.codex/rules/*.rules` — command policy, отдельный от Markdown guidance.

Claude поставляет девять shell hook handlers; Codex — десять. Они охватывают shell/patch guards, advisory secret scanning, session guidance, compaction, agent output checks и optional hints/format/verify/board behavior. Точные registrations и dependencies — в [Claude settings](../../claude/settings.template.json) и [Codex hook documentation](../../codex/.codex/hooks/README.md). Codex native delivery и trust требуют review; automation начинается OFF. Hint не является invocation, warn-only scan не обеспечивает secret isolation.

Reference material находится в provider `docs/` (для Codex `.agents/docs/`): failure modes, decision craft, self-knowledge, prompt patterns, audience register, observability и working with agents. Читайте только адресные references. [Claude kit catalog](../../claude/_kit/KIT.md), [Codex kit catalog](../../codex/_kit/KIT.md).

## Source и installed layout

```text
foureyes/
├── claude/                   → project/.claude/ (fresh staging)
│   ├── skills/, agents/, rules/, docs/, hooks/, schemas/
│   └── _kit/                 build-time packs and command templates
├── codex/
│   ├── .agents/              → project/.agents/ (reviewed lifecycle)
│   │   ├── skills/, rules/, docs/, schemas/, tools/
│   │   └── PROJECT.template.md → project/.agents/PROJECT.md
│   ├── .codex/               → project/.codex/ (reviewed lifecycle)
│   │   ├── agents/, hooks/, hooks.json, rules/
│   │   └── config.template.toml → project/.codex/config.toml
│   ├── AGENTS.snippet.md      → managed block in project/AGENTS.md
│   └── _kit/                 build-time packs and command bundles
├── tools/                    checkout operator/validation tools
├── guide/{en,ru}/            repository documentation
└── assets/                   branding
```

`_kit/` — build-time input, не второй installed runtime. Codex копирует только declared files/sections через lifecycle ownership. Installed `.agents/tools/` поставляет lint, lifecycle и migration helpers; Claude bootstrap условно устанавливает project lint helpers из checkout `tools/`. Repository validator, guides, branding и GitHub configuration остаются в checkout. Installed BASE, backups и journals сохраняются; cleanup основан на ledger. [Установка и recovery](install.md).

```sh
python3 tools/validate-kit.py --provider claude --stats
python3 tools/validate-kit.py --provider codex --stats
```
