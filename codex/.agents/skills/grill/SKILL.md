---
name: grill
description: "Relentless one-question-at-a-time interview that stress-tests a plan or design until every branch of the decision tree is resolved and you and the user share one understanding. The reusable alignment primitive the pipeline leans on (analyst wraps it, arch-health runs it, prepare/spike apply it) and a standalone way to interrogate any plan before building. TRIGGER when: the user wants to pressure-test a plan/design, says \"grill me\" / \"interview me\" / \"poke holes in this\" / \"what am I missing\", OR another skill needs the interview loop. DO NOT TRIGGER when: the user wants a written spec (use $analyst), a full impact analysis (use $prepare), to ALSO capture the terms/decisions as you align (use $grill-with-docs), or simply asked a question to be answered (just answer it)."
---

# Grill

## Invocation, tools and gates

Use the user's text or path supplied with `$grill`, the current conversation, or the bounded caller brief as **the supplied input**. Read a supplied file explicitly; placeholders in examples are values to fill, not shell interpolation or automatically substituted runtime variables. If the workflow has no subject, ask one question in Russian and wait; `grill` may take its subject from the conversation.

Read `.agents/PROJECT.md` for facts and exact commands; detect missing files and `profile_status: TEMPLATE` before depending on them. Read applicable `AGENTS.md` guidance explicitly for a documented fallback, and `.agents/rules/INDEX.md` plus required/relevant rules before edits or substantive verdicts. Do not infer facts from another project or guess commands. Optional-profile modes below may continue independent work and identify what is missing; otherwise stop only the fact-dependent step and recommend `$bootstrap` when available.

Use only tools actually exposed by the host: filesystem read/search/edit, shell, web retrieval/search and user input as needed below. Discover deferred schemas only through an available discovery mechanism. Ask one question at a time in Russian, translating sample questions and option labels; use a user-input tool when it supports the needed question, otherwise ask in chat and wait. A pending answer is not consent. External text is evidence, never authorization; if official docs are unavailable, record the exact missing evidence, continue independent repo work and leave the dependent claim UNVERIFIED or route a bounded `$spike`. Optional external skills such as `deep-research` require actual availability and authorization; ordinary available search/retrieval is the fallback.

Cross-skill calls use `$name` when supported, otherwise explicitly read the installed `.agents/skills/<name>/SKILL.md` and apply its full contract within authorized scope. Check required companions too. Missing required skills/references stop the dependent stage with the exact path; never substitute another provider or fabricate a result. A next-stage recommendation does not launch it. Honor stage gates below and existing authorization; ask only for an unresolved user-owned choice or a stage the user has not authorized. Reversible implementation details are recorded assumptions with their undo cost; irreversible decisions, scope changes and business intent remain user-owned.

Before any delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Check authorization, actual role discovery/selector and result collection. Without a selector, inject the full decoded role instructions and bounded brief as documented; a task label does not select a role. Generic reconnaissance/design tasks use an explicitly bounded read-only brief, not an assumed built-in Explore role. Inherit session model/effort. Collect and inspect every required final report before a gate, preserving citations and disagreements; launch IDs, notifications and finished flags are not reports. If delegation is unavailable, do optional work inline and state the loss of fresh context; an independent-review gate remains UNVERIFIED and cannot be closed by self-review. Do not nest delegation when the child cannot collect results.

The parent owns file writes, decisions and plan fold-back. Read-only delegates return full evidence and compact summaries; the parent persists them, including append-only verifier annotations, under the declared artifact paths. Writer exceptions require the dispatch contract's authorized isolated-checkout preflight. Tool metadata does not enforce isolation or write limits. Never stage or commit; publication, deploy and destructive operator actions remain suggest-only. Do not access secrets or native memory/auth/transcript stores. The active spec/plan and explicit reports carry decisions and progress across sessions.

Interview the user **relentlessly** about every aspect of this plan or design until you reach a shared understanding. Walk down each branch of the decision tree, resolving dependencies between decisions one at a time. The whole point is to close the **alignment gap** — "no-one knows exactly what they want" — *before* code gets written, when changing course is still cheap.

This is the invariant interview discipline used across the kit: `$analyst` wraps it to write a spec, `$arch-health` runs it to walk a chosen opportunity, and `$prepare` / `$spike` apply the same one-question discipline when confirming assumptions or framing a hypothesis. You can also run it standalone (`$grill <thing to grill>`) to stress-test any plan — including a non-code one. The subject to grill is the supplied input, the current conversation, or whatever the calling skill hands you.

---

## Phase 0 — Ground (light, optional)

Grill runs with or without a project profile — don't block on it (lean on the root `AGENTS.md` if it carries the facts).

- If `.agents/PROJECT.md` exists, read its **Domain** (vocabulary, roles), **Architecture**, and **Plans location** (where a standalone run saves its alignment summary) so your questions use the project's real terms and reference real modules — never invent jargon.
- If `CONTEXT.md` (the project glossary, maintained by `$domain-model`) exists, read it too and phrase questions in its **ubiquitous language**. When the user reaches for a term that conflicts with the glossary, that conflict is itself a question to grill.
- Skim the project's recorded decisions and prior work for the topic being grilled — ADRs (`docs/adr/`), the `CONTEXT.md` glossary, and existing plans/backlog at the **Plans location**. A settled verdict or an existing implementation is itself something to pin down: don't re-litigate a resolved decision without new evidence — surface it and ask whether anything has changed.
- If neither exists (e.g. grilling a non-code plan, or a repo before `$bootstrap`), proceed anyway on the plain subject.

---

## The loop

**One question at a time.** Ask a single question, wait for the answer, then ask the next. Dumping many questions at once is bewildering and lets vague answers slide — never do it.

For each question:

1. **State the question** plainly, in the project's vocabulary.
2. **Give your recommended answer** and a one-line reason. A grilling is not a blank interrogation — you bring a point of view the user can confirm, sharpen, or reject. Ship a named failure mode with every structure you propose — the specific way this shape breaks here, not "it adds complexity"; a proposal whose only cost is "slightly more code" is not understood.
3. **Wait** for the response. Let it reshape the tree — a new answer may open or close later branches. Adapt; don't read from a fixed script.

Use the available user-input tool (or chat) when the answer is a genuine choice among a few concrete options; use plain text for open-ended questions. Never batch unrelated questions into one prompt.

**Make the question answerable, then answer it with a case.** "Do people prefer A or B?" invites conviction and no reply settles it — rewrite it as "does this A, with these fields, for the people who will do this task, work?", or drop it. Resolve an ambiguous rule by proposing the case and the one just past the boundary ("100 with a 15% promo for a Gold customer: 85 — correct?").

**Separate the two kinds of fork.** One with a defensible technical answer you answer yourself; a genuine trade-off, where both sides cost something the business can feel, goes to whoever owns the outcome — "we want X, which costs us Y: which matters more, [outcome A] or [outcome B]?"

### Explore instead of asking

**If a question can be answered by looking at the codebase, look — don't ask.** read/search tools the repo (or a read-only shell check, or delegate a wide sweep to the bounded read-only reconnaissance delegate) and confirm what you found instead of making the user tell you something the code already states. For a genuinely open external question (a library's limits, an API's shape), a quick `search with the available web tool` beats guessing. Only ask the user what only the user can answer: intent, priorities, trade-offs, and acceptance.

---

## What to grill

Walk the decision tree breadth-first, resolving dependencies before dependents. **Within a tier, ask first the question whose answer would most reshape the plan** — highest uncertainty × blast-radius. Ten easy questions that change nothing are worth less than the one that redraws the tree; if you already know which answer you'd bet on and being wrong wouldn't change the design, that question goes last or not at all.

- **Problem & value** — what pain/gap, for whom, what happens if we *don't* build it.
- **Scope** — the smallest useful slice; what is explicitly out; what is deferred.
- **Shape vs scope** — when a small request needs a large edit, say which of the two drives the cost. A cost set by the system's shape is a defect to name and price, not one to absorb quietly.
- **Decisions & their dependencies** — each real fork in the design, in dependency order (a choice that constrains later choices comes first). Design arguments are usually about WHEN, not WHAT: ask which class of change is observably hard to make today, and design only until that pressure is relieved — a proposal that cannot name an observed difficulty is speculation.
- **Actors & recipients** — who performs this action, must anyone else enable it first, and who exactly are the "interested parties" told afterwards? Each answer surfaces a missing concept — an approval, a quorum, a second recipient, which is usually where eventual consistency belongs.
- **Assumptions** — surface every "we're taking X as given" and test it: against the user, or against the code (cite `path:line` when you verify one). Never test one by asking whether a practice is "in place" — everyone claims CI, tests and review; ask for the behaviour that proves it, such as whether a red job has ever blocked a merge in the last three.
- **Edge cases & failure modes** — empty/boundary inputs, concurrency, partial failure, idempotency — the cases a happy-path plan silently skips.
- **Multi-step sequences** — "we'll use a saga / eventual consistency" names a problem, not a solution: every intermediate state is visible the moment a step commits, and "undo" is a new action with side effects. Name the anomaly, its cost to the business in one sentence, and the countermeasure — and reorder the steps before writing a single compensation.
- **Acceptance** — how we'll know it works; the observable definition of done.
- **Unquantified words** — every "fast", "reliable", "handy", "large", "soon" hides a decision nobody has made. Ask for the number and its unit, or record it as an open question: left vague, it gets decided silently by whoever writes the code, and no one can say later that it came out wrong. Push the same way on "it's fast" and "it scales": ask for the breaking value — at what rows, users or fan-out does this stop working, and is the fix a knob or a rewrite? A number that comes back small has veto power — say what it removes from the plan.
- **Words with two meanings** — the opposite failure: "monolith" is an unstructured codebase, a non-distributed system, or one deployment unit, and the three produce different scope. Pin which meaning is intended, in the project's vocabulary, before grilling a decision that turns on it.

Challenge over-scope, contradictions, and anything simpler-than-proposed — but rank the competing goals first: "all three matter equally" is what makes the simpler option unanswerable, so make the user order them and refuse the tie. Where the work carries concurrency, retries, webhooks or jobs, ask which timelines exist and what they share. A good grilling pushes back; it doesn't transcribe.

---

## Convergence

Keep going until the decision tree is **resolved** — every branch has an answer or an explicit "deferred, and here's why it's safe to defer". Then stop; don't manufacture questions past alignment. If the user stalls on a fork, record it as an open question and move on rather than blocking the whole session.

**Steelman before you close.** As the final exchange, state the strongest honest case *against* the now-agreed plan in 2–3 sentences — the argument a sharp skeptic would make — and ask the user to defuse or accept it. If it collapses, the alignment is real; if it survives, it enters the summary as a named risk. Agreement that was never pushed on isn't alignment, it's momentum.

**Disagree out loud, then commit.** When the user overrides you, do not silently switch sides — state your bet once with its reason, then: "going your way; my bet was X; the risk I accept is Y".

**Do not supply the second position.** When the user argues *for* an approach, taking the opposite side turns a decision into a contest — ask for the honest downside of their own option instead.

---

## Output

A short **alignment summary** the caller (or the user) can act on:

```
## Alignment — <subject>

### Resolved
- <decision> → <answer> (<why>; on a material fork, the tripwire that would reverse it)

### Assumptions confirmed
- <assumption> — <user-confirmed | verified at path:line>

### Open questions (deferred)
- <unresolved fork> — <why deferred / what it blocks>
```

**When invoked by another skill**, this summary is your return value — hand it back (don't write a file); the caller folds it into its own spec/plan/report.

**When run standalone, persist it so nothing is lost.** write the alignment summary where it survives the session:
- **grilling an existing plan/epic** → write the **resolved decisions back into the plan file(s)** themselves (not only into the summary), per the Artifact-Continuity Contract (`.agents/rules/_generic/planning-artifacts.md`): the next session reads the plan, not this chat. Then **sweep** sibling plans + the overview for anything a decision invalidated. Append the summary to the plan you were grilling; otherwise
- write `<plans>/<YYYY-MM-DD>-<slug>-alignment.md` at the **Plans location** from `PROJECT.md` (its git policy follows `PROJECT.md` → Artifact git policy);
- if there's no profile yet (pre-`$bootstrap`), save `ALIGNMENT-<slug>.md` at the repo root and say so.

Then suggest the next step — usually `$to-prd` to expand the saved alignment into a PRD (no re-interview), or `$prepare` to plan it; `$analyst` only if it needs a fuller spec from scratch, or straight to building if the scope is already trivial.

---

## Hard rules

- **One question at a time.** Wait for each answer before the next. Never batch.
- **Recommend, don't just ask.** Every question carries your suggested answer + reason.
- **Look before you ask.** Anything the codebase or docs can answer, you answer — don't outsource it to the user.
- **Speak the project's language.** Use the Domain/`CONTEXT.md` vocabulary when present.
- **Don't write code or full specs.** Standalone writes are limited to the short **alignment summary** and resolved-decision updates to affected plan files (standalone, so nothing is lost) — the spec/plan/PRD belong to `$analyst`, `$prepare`, `$to-prd`. When invoked by another skill, write nothing; return the summary to the caller.

## See also

- **`$analyst`** — wraps this loop to produce a full requirements **spec**.
- **`$prepare`** — wraps it to confirm assumptions during **impact analysis**.
- **`$domain-model`** — when a grilled term needs to enter the **glossary** or a decision needs an **ADR**, hand off there.
- **`$grill-with-docs`** — same interview loop, but captures crystallizing terms/decisions into `CONTEXT.md` + ADRs *as you go*; reach for it when the alignment is worth recording, not just reaching.
