---
name: deps
description: "Audit dependency vulnerabilities and propose pins or a safe upgrade path. Use for package hygiene; skip code-level security review (audit-security) and applying an already chosen upgrade."
---
# Dependency Hygiene

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

Use the authorized artifact location and git policy. An existing request to create that artifact needs no repeated permission; resolve a missing location before writing. If input names a plan/card/spec, preserve its decisions, checks, deviations and Resume using `../implement/reference/work-log.md`. User questions are Russian; commit/PR text is English; authorship is the user’s or omitted.

Audit installed dependencies for known vulnerabilities and propose a safe response. This skill **proposes** — it never edits manifests/lockfiles or upgrades anything. The user decides.

## Phase 0 — Load project facts

Resolve Stack/package manager, the exact audit command and test command; read Dependency trust in `.agents/rules/_generic/code.md`.

## Phase 1 — Resolve the audit command

Use the exact reviewed `audit` command from Commands when configured. A package manager alone does not establish a safe command or an installed audit tool. Without the command, inspect only safe manifest/scripts and propose a command for confirmation in Russian. Do not auto-install an auditor or update its advisory database. If network access, database refresh or tool installation is needed, record the prerequisite and honor current authorization; an absent tool is UNVERIFIED, not a clean audit.

Resolve one read-only audit for the actual package manager; reject fix/force/upgrade flags or manifest/lockfile mutation. An auditor's nonzero exit may mean findings rather than tool failure: distinguish valid advisory output from an incomplete/failed run. No output or unavailable advisory data never means zero vulnerabilities.

## Phase 2 — Run & summarize

- Run the resolved audit command from the repo root (read-only flags only — never `--fix`, `--force`, or anything that mutates the lockfile).
- Parse the output and summarize **by severity** (CRITICAL / HIGH / MEDIUM / LOW). For each advisory: the package, the vulnerable vs fixed version, and a one-line description of the risk.
- Separate **direct** dependencies (you can act on directly) from **transitive** ones (pulled in by a parent — note the parent that must move).

## Phase 3 — Propose (do not apply)

For each finding, recommend an action; do not perform it:

- **Pinning:** flag unpinned or floating ranges on security-sensitive packages; recommend a committed lockfile and explicit pins per `rules/_generic/code.md`.
- **Upgrade strategy — expand → test → contract:** add the fixed version alongside, run the project's **test** command (from PROJECT.md → Commands) to confirm nothing breaks, then drop the old version. Never blind-bump across a major version without this. The agent **proposes** these commands — the user runs them (code-publish policy: the agent never edits the manifest/lockfile or commits).
- **No fix available:** note mitigations (drop the dependency, restrict its input, or accept with a tracked exception) and surface it clearly rather than burying it.
- **Upstream has stopped:** a **direct** dependency whose upstream is archived, past its stated end of life, or superseded by a named successor is a HOLD, with the evidence cited (archive notice, EOL date, the successor's own migration note); the replacement routes through `$select-tech`. Never by age alone — a stable library with no reason to release is not a finding.

## Output

```
## Dependency Audit — <package manager>
Status: <COMPLETE | FAILED | UNVERIFIED; missing prerequisites>
Command: <reviewed command actually run, or not run>
Coverage: <manifests/lockfiles; direct/transitive counts; advisory-data freshness>

### CRITICAL / HIGH
- <package> <cur> → <fixed> — <risk>. (direct | via <parent>). Proposed: <expand→test→contract | pin | mitigate>

### MEDIUM / LOW
- ...

### Pinning & strategy
- <unpinned/floating packages and the recommended pins>
```

End with one line: `X critical, Y high, Z medium, W low — N have fixes available.` Only a completed audit may report zero findings; record its date, command and advisory-data freshness. Scheduling is a recommendation, not an automation action.

## Hard rules

- Audit and propose only; never edit manifests/lockfiles, upgrade, install tooling or publish.
- Missing input defaults to the current project’s dependency scope; an explicit scope narrows it.
- Preserve failed/skipped/UNVERIFIED checks, direct/transitive dependencies, advisory IDs and sources. Code vulnerabilities route to `$audit-security` or the registered `security-reviewer`; `$deps` remains a separate dependency pass.

## See also

- `security-reviewer` agent / `$audit-security` — for vulnerabilities in *your* code.
- `rules/_generic/code.md` — the dependency-trust principles this skill enforces.
