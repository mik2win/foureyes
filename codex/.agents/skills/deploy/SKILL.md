---
name: deploy
description: "Classify a changeset against the project deploy mapping and suggest its cheapest sufficient operator command and verification. Skip rollout strategy, release readiness and active incidents."
---
# Deploy

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

Use the authorized artifact location and git policy. An existing request to create that artifact needs no repeated permission; resolve a missing location before writing. If input names a plan/card/spec, preserve its decisions, checks, deviations and Resume using `../implement/reference/work-log.md`. User questions are Russian; commit/PR text is English; authorship is the user’s or omitted.

Pick the **cheapest sufficient** deploy command for what actually changed, and hand it over as text. The supplied input optionally narrows the scope (a path, a commit range); empty = the current working tree plus the last commit.

**This skill never runs a deploy command.** Every command it produces is presented as text for the user to copy. That is not a formality: a deploy is an outward-facing, hard-to-reverse action, and "it was obviously the next step" is exactly how an unsanctioned one happens.

## Phase 0 — Load project facts

Resolve Deploy mapping, Commands/deploy and remote-probe, Architecture/local-only modules. Missing mapping is resolved in the next section.

## Missing deploy mapping

Do not guess a command. Inspect safe reviewed deploy entrypoints (build scripts, Makefile, CI and container definitions), list observed change-kind → command rows and mark costs unknown unless measured or profile-supplied. Present that concrete draft for confirmation in Russian. Persist it in `.agents/PROJECT.md` only with authorization to edit the profile. If no deployment exists, say so and stop. Until mapping is confirmed, no recommended executable command is ready.

## Phase 1 — Classify the change BEFORE choosing a command

Order matters: naming a command first and justifying it afterwards is how a 5-minute full rebuild gets suggested for a config-only edit.

```bash
git status --short          # uncommitted: staged + unstaged
git diff --name-only HEAD~1 HEAD # last commit only, when its parent exists
```

Validate the supplied path/ref/range, use argument-safe read-only Git inspection and exclude protected content. Inspect working-tree names separately from the last-commit diff; unborn/first-commit repositories have no HEAD~1, so state that and use available evidence. Bucket every touched path against the profile's mapping. Typical kinds, in the vocabulary the mapping will use:

| Change touches… | Usually means |
|-----------------|---------------|
| Application code | the cheap code-only path — sync/restart, no image rebuild |
| Config or environment only | the config-only path, if the project has one |
| Dependency manifests / lockfiles / container definition | the expensive path — a full rebuild, no shortcut |
| Generated artifacts, data, results | an artifact-sync path, or nothing at all |
| Local-only modules (per Architecture — tooling, analysis, notebooks, docs) | **no deploy** |

A changeset that spans buckets takes the cheapest reviewed action or sequence that covers every bucket. A higher cost does not prove coverage; combine only as the mapping specifies. Unmapped paths block a complete recommendation.

## Phase 2 — Name the command, and what it costs

Present exactly one recommended command plus the alternatives it beat, with the cost of each. Cost is the whole point of this skill: the difference between the cheap path and the full rebuild is usually 30 seconds versus 5 minutes, and the expensive one gets picked by default when nobody states the number. Use observed/profile-supplied costs; unknown cost remains unknown.

```
Change:      <bucket> — <the files, briefly>
Command:     <command from the profile>          (~<cost>)
Not needed:  <the more expensive command> (~<cost>) — <why this change doesn't require it>
```

If the profile's mapping does not cover what changed, say that plainly and ask rather than extrapolating to the nearest command.

## Phase 3 — The "no deploy needed" branch

This branch is a real outcome, not a failure to find a command. When everything that changed is local-only per the profile's Architecture, say **"No deployment needed"**, name the paths that led to that conclusion, and stop. Do not offer a command "just in case" — an unnecessary deploy is a real risk taken for no reason.

## Phase 4 — Post-deploy verification checklist

Hand this over with the command, as steps the user runs after it:

- [ ] **Startup check** — the project's log/status command, to confirm the service came up rather than crash-looped. This is the one step nobody should skip.
- [ ] **Read-only probe** — when configured; absent/unreachable → outstanding, no guessed host/command. Use `PROJECT.md` → Commands → `remote-probe`, to confirm the deployed surface answers.
- [ ] **New configuration** — if environment variables or config keys were *added*, they must exist on the target before the deploy is meaningful. Say which ones, by name only; do not read protected configuration or secret values.
- [ ] **State/schema change** — if the change touches persisted structure, name the migration or the state check that proves it applied — and, where something outside this repository reads that structure, the check that those readers still work.
- [ ] **Rollback line** — the exact command that returns to the previous version, stated *before* the deploy, not after something goes wrong. Missing rollback/startup/probe commands remain outstanding prerequisites; a destructive schema/data step routes to `$rollout` and cannot promise a guessed undo.

## Output

Keep it short — a classification, one command, the checklist:

```markdown
## Deploy — <what changed, one line>

**Classification:** <bucket> (<the deciding paths>)
**Run this:** `<command>`  (~<cost>)
**Not:** `<more expensive command>` (~<cost>) — <one line why>

### After it lands
- [ ] <startup check command>
- [ ] <read-only probe command>
- [ ] <config/migration notes, if any>
- [ ] Rollback: `<command>`
```

## Hard rules

- **Never execute deployment or production commands.** Read-only local Git classification is allowed; every deploy, probe, restart and rollback command is text the operator runs.
- **Classify before choosing.** The command follows from the bucket; the bucket never follows from the command.
- **Commands come from the profile.** Never invent a deploy target, and never guess at one that "looks standard" for the stack.
- **Cheapest sufficient.** Suggesting the heavy command for a light change is a finding against this skill, not a safe default.
- **"No deploy needed" is a valid, complete answer.**

## See also

- **`$rollout`** — *how* to ship something risky or irreversible (staged, flagged, reversible). This skill answers *which command*; that one answers *what strategy*.
- **`$preflight`** — the release-readiness gate that runs before you get here.
- **`$incident`** — production is already broken; mitigation comes first, and the same never-execute rule applies.
