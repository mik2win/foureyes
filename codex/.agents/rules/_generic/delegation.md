---
description: On-demand delegation craft; explicitly read before authorized dispatch or role/skill authoring. Native and host tools must be checked, and required results collected before a verdict.
paths:
  - ".codex/agents/**"
  - ".agents/skills/**"
---

# Delegation (generic)

Rules for any skill or session that spawns subagents. A subagent's context inheritance is host-specific; assume no unstated task facts — treat the prompt as a written brief, and the report as testimony.

## When a spawn is worth it

A spawn is not free: it costs a written brief, a wait, and a report you are then obliged to spot-check. Spawn when at least one of these holds:

- **Output ≫ conclusion.** The work generates far more text than the answer needs — browser and remote-host drives, log and trace reads, wide reconnaissance, competitive research.
- **Fresh context is the point.** Review, audit, refutation, plan-challenge — where your own context is the disqualification (`core.md`).
- **Genuinely parallel.** Disjoint scopes that would otherwise serialize.
- **Past your competence boundary.** Route the doubt instead of guessing through it.

Do **not** spawn when:

- The answer is one `grep` away — a brief plus a wait plus a spot-check costs more than the grep.
- The work **edits source or plan files** in the shared tree: a subagent has no `Owns` discipline and no deviation contract (`rules/_generic/parallel-wave-execution.md` — that contract is carried by a full session, not by a subagent). A separately authorized isolated checkout is an exception only after instruction inheritance and file boundaries are verified.
- You would not be able to verify the report. An unverifiable report is a guess with extra steps.
- It is a decision. Agents inform decisions; the main thread makes them.

## The delegation boundary

**The main thread keeps** anything that writes a file, decides, or is answerable to the user: every source/plan mutation; deviation classification and the call to STOP; the final report, ledger row, and commit message; and the reading of the plan plus the one or two files a step actually modifies.

**It delegates** anything that produces far more output than conclusion: long-running drives, wide reconnaissance ("where is X used across the repo"), log and trace reads, audits of what this session just wrote, per-plan conformance checks at close-out.

The split is what keeps a session's context spent on judgment rather than on transcript. Delegating a decision and hoarding a bulk read are the two ways to get it wrong, and both cost more than they save.

## The prompt is a brief

Every agent prompt carries five parts; a missing part is filled by the agent's guess:

1. **Goal** — the question to answer or artifact to produce, and *why* (one line of purpose changes what a good agent prioritizes).
2. **Scope** — where to look and, as important, where **not** to (out-of-scope trees, settled topics, other agents' territory).
3. **Output contract** — exact format and bounds (the Finding Contract for finders; a schema when the caller must parse — the kit ships it as `.agents/schemas/finding.schema.json`, the default for multi-agent fan-outs since schema-validated JSON merges mechanically and retries on mismatch; keep markdown for single-agent, human-facing runs). Unbounded output from N agents is how a fan-out floods the session that launched it.
4. **Do-NOT list** — the failure mode you'd predict for this task, stated as a prohibition ("do not propose fixes, only locate", "do not read generated dirs"). One prohibition is standing, on every brief: **never describe the fan-out to the delegate.** A brief says what to investigate and what to return; "ask the second agent", "check the panel finished", "collect the others' results" is launch machinery, not a requirement of the task — and an agent handed it opens a nested review of its own.
5. **Evidence requirement** — citations (`path:line`, command output) for every claim, and an explicit instruction to report *negative* results ("searched X, found nothing") — an agent that only reports hits looks identical to one that barely searched.

Do not rely on inherited conversation state: every fact it needs is in the prompt or in a file the prompt tells it to read. "As discussed above" is an empty reference in a fresh context.

## The evidence-file convention

Applies to every finder or probe agent in a fan-out. The parent declares an authorized evidence path before dispatch; a launch alone does not authorize a new artifact. Read-only delegates write no files, including evidence, notes and caches. They return the complete findings and citations to the parent, not only a summary.

- The parent persists the full collected report to the exact declared `<epic-or-program-dir>/evidence/<phase>-<slug>.md`, with scope, date and role/execution ID; never a tool authorship byline. If no evidence file is authorized, keep the full result in the current task and report the persistence limitation.
- After readback, the parent uses a compact summary of titles, severities and the evidence path for synthesis. A summary or notification is not a substitute for the complete collected report.

Verifiers read the evidence **files**, not the summaries; cards and reports link findings to them by relative path. Binaries stay out of the record: a screenshot lives in the scratchpad and its evidence file **describes in one line** what it showed, so the text still stands once the image is gone.

This is what makes a wide fan-out survivable — the orchestrator holds N compact summaries instead of N full reports — and what makes it re-runnable: the next pass diffs against the files instead of rediscovering, and can check any claim without this session's transcripts.

## Reports are claims, not facts

- **Spot-check load-bearing citations** before acting on a report — open the one or two `path:line`s the conclusion rests on. Trust scales with verification, not with confidence of tone.
- "All X are Y" from an agent means "all X *that its search found* are Y" — the bound is the search, not the codebase. Ask what was searched before believing "none exist" (evidence-of-absence vs absence-of-evidence, as in `$discover`).
- An **empty** return is a failed unit, not a negative finding. A subagent whose prompt overflows dies with "Prompt is too long" and from outside that is indistinguishable from "nothing to report". A negative result only counts when it is stated in words ("searched X, found none"); silence means re-run or escalate, never "clean".
- A verdict worth acting on at scale (delete list, release gate, CRITICAL finding) passes an adversarial check first — `finding-verifier`, or a second agent briefed to refute.
- **A report also tests the brief.** Use only run metrics explicitly exposed by the host; never scan native transcript/auth/memory stores. Excess calls suggest a scope gap; parameter errors suggest an unclear tool contract.

## Orchestration

- **Parallelize independent, serialize dependent.** Disjoint scopes fan out together; a stage that needs another's output waits for it. Never re-do work you delegated because waiting feels slow — two writers on one question waste both.
- **Match the role to the question.** Inherit active model/reasoning defaults. Override only with explicit authorization and an available selector; source model/effort frontmatter does not configure Codex.
- **Route doubt, don't guess through it.** When a load-bearing claim sits past your competence boundary — deep perf, security implications, framework feasibility, wide codebase facts — delegate *that doubt* (precisely scoped) to the specialized agent, a `$spike`, or the docs, instead of shipping a confident guess the caller must re-verify (`rules/_generic/core.md`). And the converse: don't re-spawn agents to re-check what a gate already verified — each doubt is routed once.
- **Vary the lens, not just the count.** N instances of the same model briefed identically are not N independent opinions — they share training, so they share blind spots, and their agreement is an echo, not accumulating evidence (failure mode #18). When stacking verifiers, give each a distinct frame: lens (correctness / security / does-it-reproduce), stance (refute vs. defend), or entry point (spec-first vs. code-first). Count clone-agreement as one opinion; lens-agreement as several.
- **Aggregate honestly.** Dedupe overlapping findings, keep source evidence, and preserve disagreement between agents as a finding in itself — two agents reading the same code to opposite conclusions is signal about the code (or the brief), never noise to average away.
- **The synthesizer does not re-investigate.** Aggregating a fan-out is reading the reports and, where they are unclear, asking their authors again — not re-running the reads and searches the finders already did. Measured in rejudge (SYN-039): a judge holding `read`/`git_diff` stops delegating and re-checks the panel itself — duplicating its work, spending the context the fan-out existed to save, and getting captured by instructions embedded in the material it reopens. Here the judge is almost always the main thread, which has every tool by definition, so this is **discipline, not configuration**: the targeted spot-check of the one load-bearing citation stays (*Reports are claims, not facts*); re-reading what the finders read does not. When no one can confirm a claim, the synthesizer **reports the uncertainty** rather than going to look for itself.
- **Scope review breadth explicitly.** Name rounds, lenses and coverage in the report; source `effort:` is not a Codex runtime dial.
- **Continue the same delegate when supported.** Use the live host's follow-up/message mechanism; do not invent tool names or assume notification delivery.
- **Collect before concluding.** Use an available result/wait primitive and consume the final output of every delegate needed for a verdict. A notification or launch ID is not the report. If a child cannot collect its own children, avoid nested delegation; perform the work inline or let the parent coordinate it.

## Runtime boundaries

Read [the runtime contract](../../docs/codex-runtime.md) before dispatch. Native role selection and host task naming are different; a task name alone does not select a TOML agent. Read the required rubric explicitly. Source `skills:`, `allowed-tools`, `maxTurns`, `context: fork` and `memory: project` are not enforceable Codex equivalents.

The source harness's `Workflow`, deferred-tool list and transcript-count tripwires have no assumed Codex counterpart. Deterministic fan-out remains an explicit user opt-in implemented only with available tools; files retain the durable record. Discover schemas through the host's actual discovery tool when needed. If a required tool is absent, name the gap and take the documented inline fallback; never fabricate a result. Progress lives in a checklist/plan file even when a native task display exists.
