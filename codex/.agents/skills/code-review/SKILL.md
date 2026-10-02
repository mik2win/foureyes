---
name: code-review
description: "Structured review of changed or specified code against this project's rules, plus real correctness/security/performance problems. TRIGGER when: the user asks to review changes, a PR, a branch, a diff, staged work, or named files (\"review my changes\", \"code review this PR\", \"check this branch\", \"review the diff\"). DO NOT TRIGGER when: the user only wants to understand how code works or learn a flow (exploration/explanation, not review)."
---

# Code Review

## Invocation, scope and runtime

Use the text/path supplied with this skill, the current task or the bounded caller brief as **the supplied input**. Read supplied artifacts explicitly; example placeholders are values, never runtime substitution or raw shell interpolation. Ask missing material questions in Russian using an available user-input tool, otherwise in chat. Existing authorization covers the stated work; only unresolved scope, business intent and irreversible choices need a new decision.

Read `.agents/PROJECT.md`, detect missing/TEMPLATE facts, and use applicable `AGENTS.md` as the explicit fallback. Read `.agents/rules/INDEX.md` and its baseline/relevant rows before edits or verdicts; `paths:` is routing metadata, not an automatic loader. Commands and project paths below come from that profile/fallback. Missing required commands or tools stop the dependent action: name the key/tool, recommend configuring it through `$bootstrap` when available, and continue independent work. `n/a` means unavailable, never a guessed runner. Execute only reviewed Commands strings with safely encoded typed arguments; an Architecture wiring probe must be resolved to a reviewed Commands entry first. Permission denial remains authoritative: report it and the operator route; never switch tools, loosen policy or use raw shell to bypass it.

Use only the live host's read/search/edit/shell/web/question capabilities. Discover deferred tools through its actual discovery interface when needed, without guessing schemas. Cross-skill calls use `$name` when supported, otherwise explicit reads of installed `.agents/skills/<name>/SKILL.md` and required companions. Missing required references block that stage with the exact path; a recommendation does not execute a later stage. Do not substitute another provider's copy.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Check actual role selector/discovery and final-result collection. With no selector, inject the full decoded role instructions and bounded brief; disclose host fallback and native selection UNVERIFIED. A task label loads no role. Inherit active model/effort; no automatic fork or filesystem isolation is assumed. Collect, validate and spot-check every required final report before a verdict; a notification, timeout or finished flag is not a report. Optional analysis may run inline with loss of fresh context stated; self-review cannot close an independent audit/verification gate. Missing independent results keep that gate UNVERIFIED and the plan PARTIAL. Parent owns plan/report writes and decisions; read-only roles return evidence only, including when reading this skill as a rubric, and do not launch its orchestration.

Honor the supplied scope and consumer policy before writes or runs, including explicit restrictions on test changes. Write only authorized owned files and artifacts; unrelated defects are findings to hand off, never permission to expand scope. A parallel wave uses targeted verification and proposed coordinator updates. Never stage, commit, push, deploy or publish; offer commands as text only. Commit/PR text stays English with no tool authorship. Never access `.env*`, credentials, private keys/PEM, secret directories or native auth/memory/transcript stores without explicit target-specific authorization. Search only permitted source paths with secret paths excluded and avoid printing values; report suspected leaks by location/name only.

When a plan/card/spec was handed in, load its linked decisions, ledger and latest log before continuing. The artifact carries scope, US/AC traceability, progress, deviations and pending verification across sessions. Resume at the first unfinished step after checking current code against recorded evidence; do not repeat unchanged completed checks or require previous chat. If input changed, rerun the affected check and record why. Keep the on-disk ledger and append the result before the final reply using the referenced work-log contract.


Review-only. Find problems; do not fix them. Every finding traces to a documented rule OR a real correctness / security / performance defect — never to taste.

**Evidence-gate every finding — the false-positive guard.** Before you flag something, prove it isn't intentional: read the callers (`rg -n` the symbol) and the change's history (`git log -p -- <file>`), and check it isn't a **sanctioned exception** — an ADR / decision record, or a `paths`-matched rule that explicitly blesses the pattern. A pattern with a logged reason is intent, not a defect. No evidence, no finding.

**Name the mechanism, not the feeling.** "Cleaner", "more idiomatic", "too complex" precedes a finding: restate it as the property of this code that makes it hard and what that costs — a wrong call invited, a change broken, a reader misled — or drop it. One feeling *is* a finding: *I cannot hold this in my head*; rank it, and say what defeated you (files, hops, the invariant).

## Phase 0 — Load profile

1. Read `.agents/PROJECT.md` — stack, architecture, dependency direction, commands. If `CONTEXT.md` exists, read it too — judge naming against the project's ubiquitous language.
2. Read INDEX baseline plus `code-quality`, `exception-patterns`, `testing`, `code` (comments/boundary validation), and `external-api-integration` when relevant. Do not fabricate separate comments/boundary-validation rule files.
3. After resolving the target (Phase 1), read every `.agents/rules/*` whose `paths` frontmatter matches a changed file. These stack/domain packs carry the framework- and library-specific checks — never hardcode such checks here. If `PROJECT.md` is missing or still `TEMPLATE`, fall back to the root `AGENTS.md` (read explicitly when needed) for stack/architecture/commands; note that you're running without a kit profile and that stack/library-specific checks are unavailable until `$bootstrap` runs, and review against the generic rules only. Only if *neither* carries the project's facts, say so.

## Phase 1 — Resolve the target

From the supplied input, in order:

- **A file or directory path** → review those files.
- **`staged`** → `git diff --cached --name-only`.
- **`HEAD~N`** (or a commit/branch ref) → `git diff <ref>...HEAD --name-only`.
- **Nothing** → working-branch diff: `git diff --name-only` (uncommitted). If empty, fall back to `git diff --cached --name-only`, then to the branch's merge-base diff.

Skip binary, lock, and generated files. Read each surviving file in full **and** its diff hunks, so you judge both the change and its context. Note each file's layer/module from `PROJECT.md` → Architecture.

**If the diff does not fit, stop and narrow — never truncate.** A truncated read loses coverage silently while the report still looks complete. Narrow explicitly instead: `git diff --stat` for the map of changes, then whole files one at a time, and name in the summary what stayed unread (`core.md` → *verdicts carry denominators*).

**Collect the change's decisions — the provenance block.** List the decisions the diff embodies before judging any of them, each tagged:

- **`[AGENT]`** — decided by an agent while building. Every row of the plan's **Deviation Report** is one of these unless its `Decided by` cell carries a quote.
- **`[USER]`** — decided by the user, and only with the user's **verbatim quote**, in its original language, unparaphrased. In a fresh review session the build conversation is gone, so the quote comes from the artifact: the Deviation Report's `Decided by` cell, which `$implement` fills at the moment of the answer. **No quote, no `[USER]` tag — it is `[AGENT]`.** An agent that "remembers" a user decision is precisely the mechanism this tag exists to catch.

An empty block is a normal outcome (the plan held, nothing was quoted) — never invent decisions to fill it. The block is context for *why the code looks like this*, never established truth: press `[AGENT]` decisions hardest, because an agent's own choice re-labelled "the requirement" is how a review walks past its own author. A `[USER]` decision that looks wrong is not silently accepted either — raise it for discussion rather than reviewing around it. **Legibility is judged before the explanation.** Before collecting the block, write down where the code alone did not tell you what it does — an unnamed load-bearing order, a value whose origin you had to trace. Not a second pass: in Phase 2 a note lands on an anchor or is dropped.

## Phase 2 — Review workflow

Examine every changed file in this focus order; stop chasing once a category is clean.

1. **Correctness** — does it do what it claims? Trace the happy path and one failure path. Edge cases (empty, boundary, null/NaN, off-by-one), error paths and their safety, type/conversion hazards, concurrency (races, shared mutable state), and side effects reaching outside the change.
2. **Security** — untrusted input reaching a sink, injection, unsafe deserialization, missing authorization/scoping, secrets or PII in code or logs, fail-open where it should fail-closed. Apply the `paths`-matched stack security rules.
3. **Performance** — repeated I/O or queries in loops, unbounded fetches, missing batching/streaming, needless allocation on hot paths. Apply stack rules for the framework's specific anti-patterns.
4. **Readability / convention** — naming, function size, duplication, dead code, wrong-layer logic and dependency-direction violations, magic values. Judge against `code-quality.md` and the matched stack packs. Four checks that list does not reach:
   - **One name, two concepts** — naming rules check a name in isolation, so a parameter reused for two concepts at two call sites passes all of them. Does it mean one thing everywhere?
   - **Each conditional, classified** — picking which object handles the case is fine; inspecting a value and supplying behaviour on its behalf means a type is missing.
   - **An abstraction that does not pay** — which error can the code no longer raise? If that list outweighs the code it simplifies, the duplication was cheaper.
   - **A public entry point, misread** — an ignored return value, or a flag assumed to raise: misreading that fails open is a finding, misreading that fails closed is not.

**Mandatory when the change writes state: the write-path check.** For every state-mutating path in the diff (persist, accumulate, finalize, publish), check idempotency and races *before* any verdict: can two paths reach the same write? does a retry or replay double-apply? is there a guard (`status='open'`, unique constraint, upsert, processed-id set) or only the caller's discipline? The invariant is already a write-rule (`.agents/rules/_generic/resilience.md` → Idempotency); this is its read-side obligation. A double-apply is CRITICAL, not a smell. If the write-path is out of the diff and you did not open it, say so in the summary rather than letting the review imply coverage (`core.md` → *verdicts carry denominators*).

**The verification question.** One lens over the change, not a separate pass: *if the behaviour this change exists to produce broke where it is actually used, would verification fail?* Trace that behaviour to its consumers (`rg -n` the symbol) instead of measuring the module's coverage, and state the concrete regression that would ship green — no demonstration, no finding, the same evidence gate as everything else. Tests that do not answer the question: ones that never executed (`testing.md` — unregistered, filtered out, skipped, disabled), assertions on source text rather than behaviour, no-throw and snapshot-only checks, and mock-only paths that never reach the changed code. Report a gap as *missing tests for changed behaviour* (STRUCTURAL).

**Mandatory: comment-quality check.** Audit every added/changed comment against `.agents/rules/_generic/code.md` — restating the code, commented-out code, debug/TODO leftovers, wrong language, multi-idea or unterminated comments. Report each as STYLE. **A notice is not a mitigation.** A risk answered with a comment, a `NOTE:`, a README line or a log warning is unmitigated — "it was documented" is no defence; a mitigation is a mechanism, or it sits where it cannot be walked past. Code that was hard to read is fixed by subtraction first, then by explaining only what survived the deletion.

For a complex or high-risk module (intricate logic, security-sensitive, large refactor), delegate a deeper pass to the **`deep-analyzer`** agent (or the **`security-reviewer`** agent when the risk is security-sensitive) and fold its findings in.

## Phase 2.5 — Adversarial verification (CRITICAL findings)

Before reporting, run every **CRITICAL** candidate through the **`finding-verifier`** agent (batches of 3–4 in parallel; its job is to KILL the finding — ambiguity defaults to REFUTED). Then:

- **CONFIRMED** → stays CRITICAL.
- **REFUTED** → dropped, with a one-line reason in a "Dropped after verification" note.
- **STALE / UNVERIFIED** → remains an explicitly uncertain candidate, described under STRUCTURAL with its original risk retained; it cannot support a verified critical or clean verdict. Missing authorized independent verification leaves the gate UNVERIFIED, not closed by parent self-review.

This is the same evidence gate `$arch-health` applies before its ranked table: a plausible-but-wrong CRITICAL costs the user more than a missed STYLE nit ever will. Skip this phase only when there are no CRITICAL candidates, or the target is a plan/epic doc (see below).

## Phase 3 — Output

Group findings by severity. Include effort and concrete harm for each finding. If a structured batch is requested, use `.agents/schemas/finding.schema.json` (`scope` plus `findings`) with CRITICAL → critical, STRUCTURAL → warning, STYLE → suggestion; retain the original severity and verifier disposition as extra data. A missing report never becomes a zero-findings batch. Each finding: `file:line` — the problem — the rule it violates **or** the concrete correctness/security/performance risk — a concrete fix. Do not apply any fix.

- **CRITICAL** — correctness bugs, security holes, data-integrity or missing-authz risks. Must fix before merge.
- **STRUCTURAL** — wrong-layer logic, dependency/convention violations, duplication, performance smells, missing tests for changed behaviour.
- **STYLE** — naming, comment-quality violations, minor readability nits.

**CRITICAL findings carry their code; STRUCTURAL and STYLE carry `path:line`.** For each CRITICAL, quote the 2–3 lines around the problem so the user decides with the code in front of them instead of blind. This applies **only to this report** — ephemeral output, read once, where a line anchor plus a snippet is the cheapest proof. It does **not** reach durable artifacts: plan files, decision records and the plan write-path below keep citing symbols, not line-anchored snippets (`rules/_generic/code.md` → *durable text cites symbols, ephemeral output cites lines*).

````
## Code Review — <target>
### CRITICAL
- `path:line` — <problem>. Violates <rule|risk>. Fix: <concrete change>.
  ```<lang>
  <the 2–3 lines around the problem>
  ```
### STRUCTURAL
- ...
### STYLE
- ...
````

End with one line: `X critical, Y structural, Z style.`

When the ask is architectural (a refactor, a new module, "is this safe to build on?"), you may additionally label the changeset with the shared quality verdict — **SOUND / SHORTCUT / HACK** as defined by the `quality-auditor` agent — mapping HACK→CRITICAL, SHORTCUT→STRUCTURAL. Same evidence gate applies: a verdict below SOUND needs the proof above — and **SOUND on a module that writes state needs its write-path opened**, else the label is bounded in words ("sound across the read-paths I opened; write-path unread").

## When the target is a plan/epic (the one write exception)

Review-only forbids fixing the code — but when the review targets a **plan or epic doc** (not app code), the Artifact-Continuity Contract (`rules/_generic/planning-artifacts.md`) applies: **the parent folds the findings into the affected plan(s)**, cross-link this review from each plan's header (and the overview's "Reviews & decisions — READ FIRST" index), and **sweep** siblings the findings touch. This updates the plan **DOC only** — never the application code, which stays review-only.

## Siblings

- To **apply** quality cleanups (style/structural fixes), point to `$refactor`.
- To **debug a specific failure**, point to `$diagnose`.
- To **close test-coverage gaps**, point to `$test`.
