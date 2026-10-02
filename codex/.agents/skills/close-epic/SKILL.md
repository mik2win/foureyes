---
name: close-epic
description: "Verify and settle one epic or a batch: terminal plans, declared runtime checks, integration, conformance, docs, priced follow-ups and an operator archive command. Skip bare progress questions and unfinished-session snapshots."
---
# Close Epic

## Scope and runtime contract

Read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and relevant task/file rows. Re-read matching rows on scope expansion; `paths:` does not activate rule bodies. Project commands, paths, vocabulary and artifact policy come from that guidance and actual code. Missing or TEMPLATE profile → use applicable AGENTS facts, mark degraded mode and ask in Russian only for facts that block this step. Never invent commands or automatically run `$bootstrap`.

Treat the supplied input as task data, never a shell macro. Resolve paths inside the authorized project and exclude environment files, secrets, credentials, private keys and native memory/auth/session/transcript stores unless specifically authorized for that target. Record names and redacted evidence only. Preserve user edits and existing artifacts. A recommendation or rubric read does not authorize later stages.

Execute only reviewed, authorized local checks; command presence is no permission grant. Deploy, publish, merge, push, tag, archive and any production/remote action are operator actions: prepare text, never execute them. Never stage or commit. Use available tools with their actual schemas; an optional connector is never a mandatory dependency. Before authorized delegation read `.agents/docs/agent-dispatch.md`; check selector, inherited instructions and final-result collection. Inherit active model/reasoning. Missing independent results stay UNVERIFIED; self-review cannot pass an independent gate. The parent owns artifact writes and verdicts.

Use the authorized artifact location and git policy. An existing request to create that artifact needs no repeated permission; resolve a missing location before writing. If input names a plan/card/spec, preserve its decisions, checks, deviations and Resume using `../implement/reference/work-log.md`. User questions are Russian; commit/PR text is English; authorship is the user’s or omitted.

The terminal counterpart of `$epic-status` and `$handoff`: verify the delivered scope, settle its artifacts and emit operator archive commands. No status flips, application changes, Git mutations or production actions. Read [reference/followups.md](reference/followups.md) only at Phase 5 for finding disposition and board authoring; skip it when earlier gates stop the close.

Input: one epic, a list of epics or a named cross-epic wave. Empty input → list candidates at the authorized backlog location and ask which to close. Resolve and print the whole set; do not silently close only its first member. Output is a per-epic report, observed E2E rows in the overview, bounded documentation fixes, approved findings/ledger and text archive commands.

## Phase 0 — Load profile and resolve the set

Resolve Plans/backlog, Archive location, Artifact git policy, ledger/changelog and exact Commands/test, board:status, board:lint, run, browser-drive and remote-probe. Only use commands actually configured and authorized. Missing profile → applicable AGENTS fallback; missing facts stop the dependent step, not unrelated evidence gathering. No archive convention → leave in place; no ledger → emit the row as text.

Read each epic’s overview, all subplans/logs, code scope and bounded Git evidence. [The wave contract](../prepare/reference/parallel-wave-execution.md) supplies layout, E2E and prompt shapes. A parent RUN-ORDER, if present inside the authorized program scope, governs execution ordering but its claims are reconciled against evidence; never create or write that parent file.

**Close-batch:** independently tier, verify, settle and report each epic. **Wave-batch:** tier the union as one unit, but retain every directory’s own E2E, conformance, ledger and archive result. Share only the integration run, topic-grouped finding inventory and delegate budget. Missing input data never quietly drops a directory.

Before authorized dispatch discover actual host schemas and read the dispatch contract. Do not assume ToolSearch, TaskOutput, Monitor, native Workflow, role preloads or a background flag. Use available final-result primitives and hold an ID→scope→result ledger. Bound concurrency to the host’s actual available capacity and at most eight live / twelve total delegates per run; split larger batches into explicit passes. Drive scopes are grouped by surface, up to three per epic; verifier batches contain three or four plans; one completeness critic covers the batch. Parent owns every write and verdict. No independent results → UNVERIFIED, never self-certified.

## Phase 1 — Are all plans terminal?

Use reviewed `board:status` or `board:lint` when supplied; quote actual output. Missing/failing command → state it and inspect manually; a failed validator is not a clean board. Compare overview rows, plan frontmatter, Implementation Logs, remaining obligations, current code and bounded commit evidence.

- DONE is terminal only with verified promised scope and checks. PARTIAL remains incomplete unless the user explicitly accepts named omissions and the resulting scope is recorded. BLOCKED, unknown, unstamped or in-progress plans are stragglers. An archived path or a DONE board row alone proves nothing.
- List stragglers with citations and stop before close. Show concrete finish/fold/drop/accept options for the operator. Never add a status header or flip a state yourself. Accepted omissions do not waive required runtime/security checks implicitly.
- Headerless plans and conflicting board/log/code evidence are unknown; propose reconciliation based on observed facts. Re-read the corrected evidence before continuing.

### Tier gate — once per logical unit

Small requires all four: ≤3 plans; ≤1 independently drivable surface; no remote/live-signal path; no accepted PARTIAL scope. Unknown resolves to Standard. Count drive mechanisms, not directories. Report the tier and counts; do not recompute it in later phases.

| Phase | Standard | Small |
|---|---|---|
| Runtime drives | Authorized read-only delegates, grouped by surface, at most three | Inline; two failed rounds trigger authorized delegation or BLOCKED |
| Deviated-plan conformance | Independent plan-verifier batches of three or four | One independent verifier for the epic; inline read at ≤2 plans is disclosed as self-review |
| Completeness | One independent critic for the batch | Required when runtime/conformance found a gap; otherwise explicitly SKIPPED |
| Integration/E2E, disposition and archive | Required checks and gates remain | Same floor; Small changes breadth/readers, never hides missing checks |

## Phase 2 — Verify the actual surfaces

Every check row carries ID, requiredness/blocking flag, surface, expected value/baseline, exact configured command, observed value, evidence, status and missing prerequisite. Status is PASS / FAIL / SKIPPED / UNVERIFIED. Inapplicable → SKIPPED with reason; inaccessible, unconfigured, denied or unobserved → UNVERIFIED. Static inspection and local tests cannot stand in for UI or deployed observation.

### 2a — Declared E2E verify block

Run each epic’s declared `## E2E verify` row, keeping its expected value and blocking classification. Append dated `## E2E results` to that overview without overwriting previous runs. Record measured values and commands, not adjectives. A blocking failure or required UNVERIFIED row stops close-out. Non-blocking failures/unobserved rows go to the disposition gate, never automatically to a card. A missing prepare-time baseline makes its delta unmeasurable; do not invent it after the change.

### 2b — No block: derive from changed paths

Use actual owned commits/logs/code to map changes to Architecture surfaces; disclose “battery derived from changed paths, not declared at prepare time”. Add claim-specific checks beyond this floor:

| Surface | Required observation / missing capability |
|---|---|
| UI | Safe local app flow with reviewed run/browser-drive and rendered-state screenshot; absent browser command → UNVERIFIED |
| HTTP API | Authorized local server happy/not-found/malformed paths and timing against a named baseline; no configured drive → UNVERIFIED |
| CLI | Reviewed changed verb with safe real arguments, stdout and expected exit; no guessed invocation |
| Data/persistence | Authorized local fixture/store checks of declared counts/nulls/uniqueness; no production connection |
| Remote/deployed | Operator runs configured remote-probe and supplies evidence; local success never proves remote health |
| Live-signal | Never drive automatically; state blast radius and leave the check to the operator |
| Library/docs/config only | Relevant configured tests plus explicit no-runtime-surface row; manufacture no browser or remote check |

### 2c — One integration pass

Run the exact full `test` command once for a batch after its covered inputs are stable; record revision/scope. A changed covered input invalidates that result. Unspecified test command → UNVERIFIED, no guessed `make test` or stack fallback. If a test suite is genuinely inapplicable, obtain/record the scope decision and its substitute before close. FAIL → verbatim failing names and stop. Required UNVERIFIED → stop with the exact prerequisite.

For delegated observations collect every final `{check_id, drove, observed, verdict, evidence}` result; notification/launch IDs are no substitute. Independently re-derive one load-bearing number from safe raw evidence and report whether it matches. Do independent local work while waiting; do not repeat delegated investigation or use absent tooling as a pass.

## Phase 3 — Plan ↔ code conformance

Select only actual dated deviation sections or accepted PARTIAL scope, not every Implementation Log or a bare “Deviation” word in prose. Match the project’s headings; typical anchored selection is `^#{2,4} +(Deviations|Plan Deviation Report)`. Read the amended plan, exact owned code, unmodified promised paths and actual checks.

Require every selected plan’s conformance result from the registered plan-verifier when the tier calls for independence. `deviated-UNLOGGED` or `step-missing-from-code` → surface evidence and wait for fix versus explicit accepted omission. Log an accepted deviation in the plan; self-review remains labeled and cannot replace required independence. Missing verifier output blocks that verdict. Optional deterministic fan-out is user opt-in with available tools only, never a presumed native Workflow.

## Phase 4 — Docs drift in both directions

**4a, docs → files:** inventory names this epic moved/renamed/deleted and bounded-search docs/code for stale references. Fix only epic-caused documentation within the budget; unrelated drift is reported.

**4b, files → docs:** inventory each added/changed public name: module/layer, exemplar/wiring, command, integration, deploy prerequisite, invariant, term and settled decision. Check durable docs/profile/rules/glossary. Zero name hits is a candidate, not proof. Each surface receives exactly one disposition: applied / proposed / carded / already documented. Reconcile `N = A + P + C + D`; persist the table as dated `## Rules & docs sync` in the epic overview, including negative results.

| Added surface | Owning artifact / action |
|---|---|
| Module/layer/exemplar/wiring | Architecture plus proof command |
| CLI/task entry | Commands and operator docs |
| Dependency/store/integration | Stack/Integrations |
| Deploy target/config-key names | Deploy mapping/Security; no secret values or protected config reads |
| Invariant/threshold | Existing owning rule; ≥2 actual silent-class failures → propose filled [invariants-rule](assets/invariants-rule.md) with enforcing symbols |
| Term/decision | CONTEXT/ADR route via domain-model or ledger; preserve settled substance |
| Convention repeated ≥3 times | Candidate for distill with occurrences; do not invent a repo-wide rule from one epic |

**Inline budget:** ≤15 changed lines of epic-caused docs/comments/docstrings/links or one-line sync in an existing profile/rule; no behavior edits. Artifact E2E/sync rows and accepted dated deviations are recordkeeping, reported separately from this fix budget. Preserve user edits. An out-of-budget edit is a paste-ready proposal with target, why and unlock; a new rule/page/profile section requires concrete approval. Only work needing other context routes to distill/retro/bootstrap. Apply authorized approved proposals here without restarting the workflow.

Never fix a source bug at close, however small. A real consequence routes to a follow-up; zero-consequence debt receives a named known-undone clause or verified path-keyed small-debt row under Phase 5. Do not card an edit merely because the inline budget ran out.

## Phase 4.5 — Completeness critic

At the required tier, collect exactly one independent completeness-critic result over everything the overviews promised, not just implemented checklists. Missing output → UNVERIFIED. Every gap receives an operator decision: reopen or record a named accepted omission. A critic finds truth/absence, not priority; findings still pass Phase 5. At Small with no gaps, report SKIPPED and the tier reason.

## Phase 5 — Findings → dispositions → approved board

Read [reference/followups.md](reference/followups.md) now. Merge five sources across the batch: flagged-not-fixed logs, non-blocking E2E gaps, accepted conformance gaps, completeness gaps and undocumented surfaces. Preserve each origin and stable finding ID. Each row lands exactly once as card / gated card / known-undone / dropped. A card requires current truth, named landing site and the closed consequence sentence; truth alone buys no session.

Record open stock before adding debt: boards, untouched >14 days, cards/not-started, parked and generation. Stock red or generation ≥2 → no new board. Zero-consequence fixes ≤10 lines, fully specified and verified, go to the profile’s small-debt register when configured, using [the template](assets/small-debt-register.md); no register path → named ledger clause, never guess a location. No row count triggers a sweep.

Only after the operator approves the concrete one-line survivor list may a board be written. ≤3 topics/run, 2–8 cards/topic, never pad to the floor. Use source-backed cards, exact routes, owned paths, dependencies and recommended launch settings without changing the active model. Follow the wave/prompt contract; ensure no cycles, dangling dependencies or ownership collisions and report optional board lint accurately. Parent RUN-ORDER edits remain proposals. Cards are plans, never implemented during close-out.

## Phase 6 — Ledger/changelog row

Draft one row per epic: topic, verified outcome, one-line summary, authoritative relative link, known-undone names and predicted-versus-actual waves/subtasks/cost/follow-ups. Completed checks are distinguished from outstanding ones; “shipped” requires operator-supplied shipment evidence. Append only after concrete approval; otherwise emit text. Propose the same outcome for a parent RUN-ORDER without editing it.

## Phase 7 — Emit archive commands

After required gates pass and dispositions are settled, emit commands using the actual archive convention. Never run a move, stage or commit. Check destination collision/parent path before recommending. Local ignored artifacts → plain operator `mkdir`/`mv`, no staging. Shared artifacts → operator `git mv`, then explicit individual approved file paths for staging/commit; no `-A`, `.`, bare directory or byline. Commit subject/body English. No archive convention → leave in place and report bookkeeping-only.

## Output

Lead a batch with one row for every named epic, including stopped/deferred ones:

| Epic | Terminal evidence | Tier/counts | Blocking E2E | Integration | Conformance | Inline lines | Disposition | Ledger | Archive |
|---|---|---|---|---|---|---|---|---|---|
| <epic> | PASS/STOP | Small/Standard + why | observed/required | result | result/missing | N | named rows | drafted/approved | text/not ready |

Per epic include check rows, measured values/baselines, re-derived number, conformance citations, reconciled Rules & docs sync, paste-ready proposals/unlocks, stock line, every finding disposition, approved board/wave/prompt locations and ledger/archive text. Persist check/sync evidence in the overview. State overall CLOSED / NOT CLOSED / PARTIAL BATCH with exact next operation; no required skipped/unverified surface masquerades as closure.

## Hard rules

- Operator executes every publication, deployment, production/remote action and archive/Git mutation. Never flip status or widen ownership.
- No close on a blocking failure, required unobserved check, missing required independent result or unresolved conformance gap. Accepted omissions are named decisions, never silent scope shrinkage.
- No guessed command, fabricated baseline, automatic rule loader, transcript recovery or native memory claim. Optional tooling stays optional; its absence is visible.
- Preserve all existing artifacts/user edits; report every input epic and every finding once, with denominators that reconcile. No behavioral inline fixes.
- No new board with red stock, generation ≥2 or unapproved contents. No consequence sentence → known-undone or verified ride-along row; no automatic debt sweep.

## See also

- `$epic-status` — cheap read-only progress; `$handoff` — unfinished work snapshot.
- `$prepare` and [wave contract](../prepare/reference/parallel-wave-execution.md) — decomposition, drives and prompts; `$implement` — execution/logs.
- `$preflight` — release gate; `$triage` — local issues; `$retro` — repeated lessons.
- [Follow-ups](reference/followups.md), [small-debt register](assets/small-debt-register.md), [invariants rule](assets/invariants-rule.md) — conditional authoring contracts.
