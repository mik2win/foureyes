[← README](../../README.ru.md) · [English](../en/why.md) · **Русский**

# Почему FourEyes устроен так

## Слой дисциплины

FourEyes связывает этапы workflow явными input/output gates. Профиль хранит факты; skills — процедуры; plans — scope и resume state. Ограниченный формат findings связывает evidence, severity и concrete harm, чтобы reviewer мог оценить результат без чтения неограниченного transcript.

Reference material providers объясняет [agent failure modes](../../claude/docs/agent-failure-modes.md), [decision craft](../../claude/docs/decision-craft.md), [working with agents](../../claude/docs/working-with-agents.md) и [claims about code](../../claude/docs/claims-audit-patterns.md). Эквивалентные workflow references также поставляются в [Codex docs](../../codex/.agents/docs/). Это design contracts; наличие файлов не доказывает native activation или улучшение качества.

## Workflow и адаптация проекта

`discover` → `analyst` → `prepare` → `implement` даёт каждому этапу адресный artifact. Review и tests оценивают implementation; missing gate остаётся открытым. `PROJECT.md` задаёт stack, paths, exact commands, domain и artifact policy, позволяя generic skills работать с разными проектами. Stack packs выбираются явно и согласуются с фактическими conventions.

Durable plans, deviation reports, handoffs и `retro` поддерживают долгую работу и накопление уроков. Delegation briefs задают scope, required rubrics и output contracts. Independent review требует collected independent results; несколько labels или parent review своей работы не дают такого evidence.

## Модель distribution

У каждого provider свой project-local payload. Claude копирует `claude/` в `.claude/` для fresh setup, затем `/bootstrap` адаптирует его. Codex устанавливает declared `.agents/` и `.codex/` files и managed AGENTS block через deterministic Python lifecycle. Installed helpers работают без source checkout; updates требуют явного нового release. [Установка и обновление](install.md).

| Contract | Claude Code | Codex |
|---|---|---|
| Invocation | `/name` | `$name` или `/skills` |
| Project facts | `.claude/PROJECT.md` | `.agents/PROJECT.md` |
| Markdown rules | Native scoped rules | Explicit AGENTS/INDEX routing |
| Roles | Markdown agent definitions | TOML roles; host selection требует проверки |
| Runtime policy | Settings и hooks | Permission profiles, command rules и reviewed hooks |
| Review format | Output style | Явно читаемый output contract |

Copy-in сохраняет project ownership и adaptations. Exact manifests и retained BASE bytes позволяют согласовывать изменения; missing BASE требует manual decision. Границы lifecycle тоже видимы: нет whole-repository copy, автоматического home/trust import или автоматического bidirectional sync между providers.

## Что подтверждает evidence

Исторические [Claude A/B evidence](evidence.md) включают отрицательные находки об always-on tier и implicit activation. Они не измеряют Codex. Поддержка Codex file lifecycle/migration и native interface syntax не доказывает model-quality uplift, operational parity или all-platform enforcement. Перед использованием runtime behavior проверьте actual activation и permissions.

## Истоки и лицензия

FourEyes использует идеи [Matt Pocock's skills](https://github.com/mattpocock/skills) и [obra/superpowers](https://github.com/obra/superpowers): one-question interviews, живой язык домена, deep-module design и discover→ship methodology. FourEyes добавляет bounded multi-agent findings, durable stage contracts и project-adaptive distribution. Заимствована методология, не текст. Оба upstream и FourEyes используют [MIT License](../../LICENSE).
