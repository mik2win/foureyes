---
name: scaffold
description: "Add a new module, component, command or adapter modelled on an existing one: read the canonical exemplar first, place it per the profile's Architecture, wire it into every registration point, and prove each wiring with a command rather than by reading the code. Built around the failure this task actually has — a registration that never took raises nothing, and the new thing is simply absent from the listing. TRIGGER when: the user asks to add a new module / component / command / adapter / provider \"like the existing one\", or to create a new artifact modelled on an exemplar, in a project that has an extension point (a registry, a composition root, a plugin directory). DO NOT TRIGGER when: the work is a whole feature that needs a plan first — that is $prepare; it is one known edit inside files that already exist — $implement; the contract or the seam itself is what needs designing — $api-design or $codebase-design; the new thing is throwaway exploration — $prototype."
---

# Scaffold: the supplied input

## Invocation, scope and runtime

Use the text/path supplied with this skill, the current task or the bounded caller brief as **the supplied input**. Read supplied artifacts explicitly; example placeholders are values, never runtime substitution or raw shell interpolation. Ask missing material questions in Russian using an available user-input tool, otherwise in chat. Existing authorization covers the stated work; only unresolved scope, business intent and irreversible choices need a new decision.

Read `.agents/PROJECT.md`, detect missing/TEMPLATE facts, and use applicable `AGENTS.md` as the explicit fallback. Read `.agents/rules/INDEX.md` and its baseline/relevant rows before edits or verdicts; `paths:` is routing metadata, not an automatic loader. Commands and project paths below come from that profile/fallback. Missing required commands or tools stop the dependent action: name the key/tool, recommend configuring it through `$bootstrap` when available, and continue independent work. `n/a` means unavailable, never a guessed runner. Execute only reviewed Commands strings with safely encoded typed arguments; an Architecture wiring probe must be resolved to a reviewed Commands entry first. Permission denial remains authoritative: report it and the operator route; never switch tools, loosen policy or use raw shell to bypass it.

Use only the live host's read/search/edit/shell/web/question capabilities. Discover deferred tools through its actual discovery interface when needed, without guessing schemas. Cross-skill calls use `$name` when supported, otherwise explicit reads of installed `.agents/skills/<name>/SKILL.md` and required companions. Missing required references block that stage with the exact path; a recommendation does not execute a later stage. Do not substitute another provider's copy.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Check actual role selector/discovery and final-result collection. With no selector, inject the full decoded role instructions and bounded brief; disclose host fallback and native selection UNVERIFIED. A task label loads no role. Inherit active model/effort; no automatic fork or filesystem isolation is assumed. Collect, validate and spot-check every required final report before a verdict; a notification, timeout or finished flag is not a report. Optional analysis may run inline with loss of fresh context stated; self-review cannot close an independent audit/verification gate. Missing independent results keep that gate UNVERIFIED and the plan PARTIAL. Parent owns plan/report writes and decisions; read-only roles return evidence only, including when reading this skill as a rubric, and do not launch its orchestration.

Honor the supplied scope and consumer policy before writes or runs, including explicit restrictions on test changes. Write only authorized owned files and artifacts; unrelated defects are findings to hand off, never permission to expand scope. A parallel wave uses targeted verification and proposed coordinator updates. Never stage, commit, push, deploy or publish; offer commands as text only. Commit/PR text stays English with no tool authorship. Never access `.env*`, credentials, private keys/PEM, secret directories or native auth/memory/transcript stores without explicit target-specific authorization. Search only permitted source paths with secret paths excluded and avoid printing values; report suspected leaks by location/name only.

When a plan/card/spec was handed in, load its linked decisions, ledger and latest log before continuing. The artifact carries scope, US/AC traceability, progress, deviations and pending verification across sessions. Resume at the first unfinished step after checking current code against recorded evidence; do not repeat unchanged completed checks or require previous chat. If input changed, rerun the affected check and record why. Keep the on-disk ledger and append the result before the final reply using the referenced work-log contract.


Create a new artifact of a kind this repo already has, and leave it **provably wired**. The checklist below says *what* must exist; the exemplar says *how it looks here*. Where another skill already owns a step, this one links to it instead of restating it.

## Phase 0 — Load profile, then read the exemplar FIRST

- [ ] `PROJECT.md` → Architecture → **Canonical exemplars** names the nearest existing thing of the same kind. Read it end to end, plus the file where it is registered.
- [ ] Mirror that shape — **do not invent structure from this checklist alone**.
- [ ] The exemplar is a candidate, not an authority (`rules/_generic/code-quality.md`): if it carries a known wart, say so and deviate on purpose, not by accident.
- [ ] No exemplar exists → this is not scaffolding. Route to `$prepare` (a new kind of thing) or `$api-design` (a new contract) and stop.

## Phase 1 — Placement

`PROJECT.md` → Architecture decides the layer, the directory, and where this logic must **not** go. Do not re-derive it from the file tree when the profile answers it.

## Phase 2 — Registration points

This is the phase the skill exists for. A new artifact usually fails here, and nothing complains.

- [ ] List **every** registration point from `PROJECT.md` → Architecture → **Wiring / registration points**. For each one: the file, the edit, and the command that proves it took.
- [ ] **Load-bearing side-effect import.** An import whose only job is to run a decorator or a registration call looks removable and is not. Skip it and there is no error — the artifact is just missing from `--help`, the list, the menu. Tests pass, review passes, the thing is not there.
- [ ] **Proof is a command, not a reading.** `<cli> --help`, a list subcommand, a route dump, the registry length printed in one line. Reading the import proves you wrote it, not that it ran.
- [ ] Coordinated edits land in **one session**: an enum member, a dictionary entry and an import that must agree are one edit, not three — partial application drifts silently.
- [ ] A shared registry file is a **serialization point** (`rules/_generic/parallel-wave-execution.md`): in a parallel wave exactly one session touches it, and the others declare it as a dependency.

Sort the touchpoints before editing — the third column is what stops collateral edits:

| Kind | Meaning |
|------|---------|
| **Always** | the registry / composition root / manifest entry, without which the artifact does not exist |
| **Conditional** | only under a named condition (a template file, a config slot, a new event channel) — name the condition, then check whether it holds |
| **Zero-edit — do NOT touch** | consumers that resolve the artifact dynamically by name; editing them is the classic scaffolding regression |

## Phase 3 — Smoke run, then parity

- [ ] Run it. `PROJECT.md` → Commands; the bar is `$implement` §Behavior Check — exercise it, do not just compile it.
- [ ] **Parity with the exemplar**: run the same command against the exemplar and against the new artifact and compare the outputs shape for shape. State the one difference you expect, and confirm nothing else differs. "It imports" is not the bar; "it does what its neighbour does" is.

## Output

Keep it short: what was created; each registration point with its proving command **and the line of output that proves it**; the parity comparison; pending verification/coverage and any plan/card work-log path; then a commit block as text — explicit paths, never run (`rules/_generic/core.md`).

## Persist to the artifact

When handed a plan/card/spec, follow [`../implement/reference/work-log.md`](../implement/reference/work-log.md): keep its scoped rows on disk, append registration commands and observed output plus deviations before the final reply. A bare module/exemplar request needs no new plan. Missing registration proof remains PARTIAL, never done.

## Hard rules

- **Exemplar before structure.** A structure invented from this checklist is a finding against this skill.
- **An unproven registration counts as not done.** No command, no claim.
- **Never self-enable on a live or production path.** Scaffold it disabled and ask.
- **No plan is written here.** If the work turns out to need one, stop and route to `$prepare`.

## See also

- `$prepare` for a new shape or broad feature; `$implement` for edits in existing files.
- `$api-design` / `$codebase-design` for a new contract or seam; `$prototype` for throwaway exploration.
