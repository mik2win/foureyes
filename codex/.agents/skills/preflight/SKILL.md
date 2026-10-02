---
name: preflight
description: "Assess release readiness with tests, security, dependencies, docs, config and actual runtime checks; report GO, GO-WITH-RISKS or NO-GO. Skip single-diff review and epic bookkeeping."
---
# Preflight

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

Use the authorized artifact location and git policy. An existing request to create that artifact needs no repeated permission; resolve a missing location before writing. If input names a plan/card/spec, preserve its decisions, checks, deviations and Resume using `../implement/reference/work-log.md`. User questions are Russian; commit/PR text is English; authorship is the user’s or omitted.

The last gate before code leaves the machine. `$close-epic` settles the *plans*; this settles the *release*: everything between "the code is done" and "the code is out" that is checkable, checked once, in one report. Propose-only — the deploy command is **suggested, never run** (the kit's code-publish policy stands: the user ships).

The supplied input optionally names the release scope (a tag/ref like `v1.4.0..HEAD`, a branch, or free text); empty = resolve in Phase 1.

---

## Phase 0 — Load project facts

Resolve Commands/test/lint/typecheck, Deploy mapping, Integrations, Plans location and release/CI conventions. Read CONTEXT.md when present.

## Phase 1 — Resolve the release scope

Determine what is shipping, in order of preference:

1. The supplied input as a ref/range → `git log --oneline <range>` + `git diff <range> --stat`.
2. Last release tag → `git describe --tags --abbrev=0` then `<tag>..HEAD`.
3. No tags → merge-base with the default branch, or ask via the available user-input tool, in Russian.

List the commits and changed files that constitute the release. **If the working tree is dirty, flag it first** — shipping with uncommitted changes is a NO-GO finding unless the user says those files are out of scope.

Validate refs/ranges as data and exclude protected paths from diff/content reads. A nonexistent tag, unknown default branch or unborn repository is a missing scope fact, never a reason to run a remote command or invent a baseline.

## Phase 2 — Run the gates

Every gate gets `PASS / WARN / FAIL / SKIPPED / UNVERIFIED`, requiredness, command/source, observed result and reason. Continue independent safe checks after failure. SKIPPED means genuinely inapplicable with an explanation; missing tool/command/permission or unobserved surface means UNVERIFIED. Never count either as a completed check.

1. **Tests** — the exact full `test` command from Commands. Any failure → FAIL with failing names verbatim. Unconfigured command → UNVERIFIED, do not guess a stack default.
2. **Lint/typecheck** — configured commands; FAIL on errors, WARN on warnings, unavailable applicable checks UNVERIFIED.
3. **Dependencies** — explicitly read `$deps` and compose its read-only audit within release scope, using a reviewed command. There is no native Skill dispatcher or invented quick mode. Known exploitable shipped vulnerability → FAIL; other findings → WARN; incomplete audit → UNVERIFIED. Missing required skill path stops that component.
4. **Security** — authorized scoped `security-reviewer` through dispatch, explicitly reading `.agents/skills/audit-security/SKILL.md` as rubric. CRITICAL → FAIL, HIGH → WARN. Without independent execution/results, a scoped parent rubric read can inform the report but the independent gate stays UNVERIFIED. No `security-review` alias; dependency hygiene stays separate.
5. **Docs drift** — inspect user-facing names changed by this release and cite stale docs. Run a reviewed reference-check command only when supplied by the project. Do not assume an installed helper or silently baseline its findings. Missing applicable validator → UNVERIFIED; manual bounded reference inspection is recorded as such.
6. **Config/migrations/flags** — inspect only authorized non-secret sources and diff paths; new key names, migrations and flag defaults must have documented deploy prerequisites. Missing required deploy step → FAIL. Protected target configuration is not evidence until operator-supplied redacted confirmation; unknown readiness → UNVERIFIED.
7. **Behavior spot-check** — identify actual affected UI/API/CLI/data/local/remote/live-signal surfaces. Drive safe local flows only with reviewed configured commands and current authorization; record observed values. Missing browser-drive/run/probe → UNVERIFIED with exact missing prerequisite. Remote or production checks are operator actions; mark outstanding until supplied evidence. No runtime surface → SKIPPED with reason; static parse/tests do not prove live behavior.

Persist checks and stale-evidence markers in the report. A recorded command is not an observed execution, and a local pass never proves deployed health.

## Phase 3 — Changelog draft

From the Phase 1 commit list, draft a changelog section grouped **by user-visible effect** (Added / Changed / Fixed / Security — or the project's existing changelog format if one exists; follow it). One line per meaningful change, in the project's vocabulary — not a raw commit dump. If the project keeps a `CHANGELOG.md`, show the draft **for the user to paste or approve** — apply it only on confirmation.

## Phase 4 — Verdict & report

Write the report to `<plans>/<YYYY-MM-DD>-preflight-<scope>.md` and print it:

```markdown
# Preflight — <scope>

| Gate | Status | Evidence |
|------|--------|----------|
| Tests | PASS/WARN/FAIL/SKIPPED/UNVERIFIED | <counts / failing names> |
| Lint/typecheck | | |
| Dependencies | | |
| Security | | |
| Docs drift | | `path:line`s |
| Config & migrations | | |
| Behavior spot-check | | drove <flow> → observed <result> |

## Verdict: GO | GO-WITH-RISKS | NO-GO
- NO-GO: any FAIL or required UNVERIFIED gate — list the blockers, each with its fix route
  ($diagnose, $test, $deps, security fix …).
- GO-WITH-RISKS: no required missing checks; WARNs or optional UNVERIFIED only — each risk named with owner ("ship and fix forward" needs
  the user to say so).
- GO: every applicable required gate PASS; all inapplicable SKIPPED rows explained. User risk acceptance is quoted, never inferred.

## Changelog draft
<the Phase 3 section>

## Deploy (suggested — run it yourself)
<reviewed command(s) from Deploy mapping, or mapping unresolved; verification prerequisites and operator-only checks>
```

## Hard rules

- **Never deploy, tag, commit, or push.** Output the commands; the user runs them.
- **Report the whole board.** Run every applicable gate even after a FAIL — a NO-GO with one known blocker beats three consecutive surprise NO-GOs.
- **Failures verbatim.** Failing test names and vuln IDs are quoted, not summarized away.
- **A skipped gate is a stated gate.** "Skipped — <reason>" in the row; never silently absent.
- **Facts from PROJECT.md.** Commands, deploy mapping, docs locations — never hardcoded.

## Cross-reference

- **Before this:** `$close-epic` (epic bookkeeping), `$code-review` + `$test` (per-change quality). **Components it orchestrates:** `$deps`, `security-reviewer` agent.
- **On NO-GO:** `$diagnose` (failures), `$test` (coverage), `$audit-security` (deep security).
- **After ship:** `$retro` — feed what preflight caught back into the kit's rules.
