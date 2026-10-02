---
name: perf
description: "Measurement-first performance work — define the budget and metric, measure a reproducible baseline, profile to find the REAL hotspot, fix the biggest lever first (algorithmic before batching/caching before micro), re-measure after every single change, stop at the budget. TRIGGER when: something is slow, memory-hungry, or the user wants it faster/cheaper (\"optimize\", \"why is this slow\", \"speed this up\", \"reduce latency/memory\"). DO NOT TRIGGER when: it's a correctness bug that happens to involve time (timeout because of a hang → $diagnose), or a whole-codebase perf *audit* with no target metric (use the performance-analyzer agent directly)."
---

# Performance Work: the supplied input

## Invocation, scope and runtime

Use the text/path supplied with this skill, the current task or the bounded caller brief as **the supplied input**. Read supplied artifacts explicitly; example placeholders are values, never runtime substitution or raw shell interpolation. Ask missing material questions in Russian using an available user-input tool, otherwise in chat. Existing authorization covers the stated work; only unresolved scope, business intent and irreversible choices need a new decision.

Read `.agents/PROJECT.md`, detect missing/TEMPLATE facts, and use applicable `AGENTS.md` as the explicit fallback. Read `.agents/rules/INDEX.md` and its baseline/relevant rows before edits or verdicts; `paths:` is routing metadata, not an automatic loader. Commands and project paths below come from that profile/fallback. Missing required commands or tools stop the dependent action: name the key/tool, recommend configuring it through `$bootstrap` when available, and continue independent work. `n/a` means unavailable, never a guessed runner. Execute only reviewed Commands strings with safely encoded typed arguments; an Architecture wiring probe must be resolved to a reviewed Commands entry first. Permission denial remains authoritative: report it and the operator route; never switch tools, loosen policy or use raw shell to bypass it.

Use only the live host's read/search/edit/shell/web/question capabilities. Discover deferred tools through its actual discovery interface when needed, without guessing schemas. Cross-skill calls use `$name` when supported, otherwise explicit reads of installed `.agents/skills/<name>/SKILL.md` and required companions. Missing required references block that stage with the exact path; a recommendation does not execute a later stage. Do not substitute another provider's copy.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Check actual role selector/discovery and final-result collection. With no selector, inject the full decoded role instructions and bounded brief; disclose host fallback and native selection UNVERIFIED. A task label loads no role. Inherit active model/effort; no automatic fork or filesystem isolation is assumed. Collect, validate and spot-check every required final report before a verdict; a notification, timeout or finished flag is not a report. Optional analysis may run inline with loss of fresh context stated; self-review cannot close an independent audit/verification gate. Missing independent results keep that gate UNVERIFIED and the plan PARTIAL. Parent owns plan/report writes and decisions; read-only roles return evidence only, including when reading this skill as a rubric, and do not launch its orchestration.

Honor the supplied scope and consumer policy before writes or runs, including explicit restrictions on test changes. Write only authorized owned files and artifacts; unrelated defects are findings to hand off, never permission to expand scope. A parallel wave uses targeted verification and proposed coordinator updates. Never stage, commit, push, deploy or publish; offer commands as text only. Commit/PR text stays English with no tool authorship. Never access `.env*`, credentials, private keys/PEM, secret directories or native auth/memory/transcript stores without explicit target-specific authorization. Search only permitted source paths with secret paths excluded and avoid printing values; report suspected leaks by location/name only.

When a plan/card/spec was handed in, load its linked decisions, ledger and latest log before continuing. The artifact carries scope, US/AC traceability, progress, deviations and pending verification across sessions. Resume at the first unfinished step after checking current code against recorded evidence; do not repeat unchanged completed checks or require previous chat. If input changed, rerun the affected check and record why. Keep the on-disk ledger and append the result before the final reply using the referenced work-log contract.


## Principle

**No optimization without a measurement — intuition names the wrong hotspot more often than not**, and a model's intuition is trained on other people's codebases. The profile decides where to work; the baseline decides whether it worked; the budget decides when to stop. An optimization that was never measured is a complexity purchase with an unknown price and an imagined benefit.

## Phase 0 — Load profile

Read `.agents/PROJECT.md` (Commands — test/run/bench if present; Architecture; Integrations — external calls are frequent culprits) and applicable rules. Missing/TEMPLATE → fall back to the root `AGENTS.md` (read explicitly when needed) when it carries those facts, noting you're running without a kit profile; only if *neither* has them, STOP, `$bootstrap` first.

## Phase 1 — Budget and metric (before any code is read)

- **One metric, named precisely**: p95 latency of endpoint X / wall-time of job Y / RSS after N ops / cold-start / throughput — not synonyms. Throughput trades against response time, and responsiveness (how fast the request is acknowledged) is a third axis, answered by a job id and progress, not by shorter work. "Faster" is not a metric; ask which is meant.
- **The budget**: the number at which this is *done* ("p95 < 300ms", "import of 100k rows < 2min"). From the user if it's product-facing (one question, with your recommended number); from you (stated) if it's internal. **No budget → no stopping criterion → optimization becomes a hobby** — don't start without one.
- **Realistic load shape**: the N, the data skew, the concurrency this must hold at (`code-quality.md` → algorithmic sizing). Measuring at toy N is measuring nothing.
- **Floor before the profile**: serial waits on the path add up; parallel ones cost the slowest alone. Floor already over budget → escalate per Phase 5, don't profile.
- **Rank the outcomes the budget implies**: fast success > fast failure > slow success > slow failure. Past the budget a slow answer is not a partial success — it holds resources on both sides, and from outside "very slow" and "down" look the same. Say what the path does when it exceeds the number: refuse, degrade, or take the work off the caller's clock.

## Phase 2 — Baseline, reproducibly

Use the smallest **repeatable** measurement of the named operation and authorized workload: the profile's bench command, an explicitly reviewed measurement command recorded in Commands for the real operation — warm-up excluded, ≥3 runs, report median + spread. Save the exact command in the report so anyone can re-run it. Build it at production's construct-to-call ratio — the wrong ratio validates the opposite fix. Missing bench/run/workload → return baseline UNVERIFIED with the exact missing command and load shape; do not run an unspecified workload. If the operation can't be exercised reproducibly, that's the first task — a perf fix you can't measure is a guess wearing a stopwatch.

## Phase 3 — Profile: find where the time actually goes

Use the stack's profiler (from rules/PROJECT.md; retrieve its official docs with an available web tool if unsure — not from memory). No profiler available → propose coarse timers around the operation's phases and a reviewed profile command before running them; do not guess a profiler command. **Predict before you peek** (`core.md`): write down where you *think* the time goes, then look — a wrong prediction here is the cheapest possible lesson about this codebase. Attribute the budget: "78% in <fn> at `path:line`, of which 60% is the N+1 to <service>". The top item is the only sanctioned target. If the work is a graph rather than a line (pipeline, fan-out, parallel jobs), the profile is the critical path through it: time cut off that path changes the total by nothing.

## Phase 4 — Fix the biggest lever, one change at a time

Lever order — never micro-tune while a bigger lever is unpulled:

1. **Don't do the work**: cache the answer, dedupe the calls, early-exit, move it off the hot path / async, do it once at startup.
2. **Do it in bulk**: batch the N+1 (queries, HTTP, IPC), vectorize, stream instead of materializing.
3. **Do it with the right algorithm/structure**: the O(n²) scan → index/hash/sort; the linear search in a loop → set; per `code-quality.md` sizing.
4. **Micro**: allocation churn, serialization, hot-loop costs — only inside the measured hotspot, only after 1–3 are exhausted.

Per change: state the expected effect ("batching should cut ~60% of the 78%"), apply **one change**, re-run Phase 2, keep or undo only this run's attributable change on the numbers, preserving existing user edits. Two changes at once = attribution destroyed. Correctness stays gated: the suite runs after each kept change. **Put the compromise in the effect layer.** Batching, paging and caching belong in the code that already does I/O — keep domain functions phrased over "zero or more X". Purity is not the test: one that grew a `page_size` or a cursor is still pure and now knows the storage.

**Caching is a liability, declared**: every cache added names its invalidation trigger, staleness bound, and memory ceiling — an uninvalidated cache is a scheduled `$diagnose` session, and a key missing anything the answer depends on (including what the handler mixes in while building it) serves one user's data to the next. Name the reads that must never be cached — user-scoped, time-sensitive. The same question is owed by everything else a change accumulates — rows, log files, files on disk, an in-memory seen-set: name what reclaims it, in this change. An unbounded key space is not yet a cache. **Precomputed derived data has two paths.** Precompute for the rows read often enough to pay for the write, compute on read for the tail — then say which rows fall on which side, and what a read costs when the hot ones turn out to be in the tail. That case decides the split.

## Phase 5 — Stop at the budget

Budget met → **stop**. Further optimization is negative-value work: complexity bought with no requirement behind it. Report over-budget ideas as a ranked "if it's ever needed" list instead of implementing them. Budget NOT reachable at this altitude (the architecture is the bottleneck — sync pipeline, chatty protocol, wrong storage) → **stop and escalate** per `core.md`: that's a `$prepare`-level redesign decision, not a hot-loop patch.

## Report

```
## Perf: <operation> — <BUDGET MET / NOT MET / ESCALATED / BASELINE UNVERIFIED>
Metric & budget · Baseline → Final (median ± spread, exact command)
Profile: where the time went (top-3, % + path:line)
Changes kept: <one line each — lever, expected vs actual effect, domain signature it changed>
Changes reverted: <what didn't pay + the number that said so>
Caches added: <trigger / staleness / ceiling> or none
Regression guard: <perf test / bench command + threshold recorded where>
Not optimized (over budget met): <ranked list>
```

**Handed a plan or card file?** Append this report to it as `## Perf Log — <date> — <verdict>`, following [`../implement/reference/work-log.md`](../implement/reference/work-log.md). Keep the ledger and deviations on disk during the run. The re-measure on the production host goes under `Re-check later`. List the file in the commit suggestion. No artifact → the report stays in chat.

Offer to add the bench command + threshold as a regression guard (a perf test or a CI step) — a perf win without a tripwire erodes silently.

## Hard rules

- **No edit before a baseline; no keep without a re-measure.** Numbers, not adjectives.
- **One change per measurement.**
- **The profile picks the target** — never optimize code the profile didn't indict, however ugly it looks (route that to `$refactor` as a separate pass).
- **Suite green after every kept change** — a fast wrong answer is a regression.
- Report expected-vs-actual for every change: misses are calibration data, not shame.

## See also

- `performance-analyzer` agent — broad audit / second opinion on a hotspot.
- `$diagnose` — when "slow" is actually "hanging/broken"; `$rollout` — shipping a risky perf change behind a flag; `rules/_generic/core.md` — predict-before-peek.
