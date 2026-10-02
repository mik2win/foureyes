---
name: threat-model
description: "Model threats before building a feature: entry points, trust boundaries, abuse paths and mitigations landed as AC, plan steps or user-accepted risks. Use for design-time security; use $audit-security or an authorized security-reviewer for existing code."
---
# Threat Model

Input: a feature description, spec or plan; if absent, ask for its surface before threat analysis. Output: cited entry/trust/data/actor tables and dispositions landed in the authorized spec/plan as numbered AC, Verify steps or explicitly user-accepted risks, with an optional durable model. Application code stays read-only.

## Runtime, scope and artifacts

Use the supplied input as task data, never shell interpolation. Read `.agents/PROJECT.md`; if absent or `profile_status: TEMPLATE`, use applicable `AGENTS.md` facts and state the fallback. Stop only the dependent step when required facts are absent, naming `$bootstrap` as the setup route. Commands must come from the reviewed profile or a safe, reviewed project declaration; no command guessing or execution merely to discover what a script does. Check effective permission and consumer policy before runs or writes. A denied command stops that operation; do not bypass it with another tool.

Before substantive design/review or edits, read `.agents/rules/INDEX.md`, its baseline and matching task/scope rows. Re-read matching rules when scope expands. `paths:` is descriptive routing metadata, not automatic loading. Use actual project code, fixtures, glossary and decisions as evidence; kit examples describe techniques and are never architecture facts about this project. Reuse an existing module/interface before proposing an abstraction; textual duplication alone does not justify a shared generator or another provider framework.

Use only the live host's available tool schemas. Cross-skill invocation is `$name` or an explicit read of the installed `.agents/skills/<name>/SKILL.md` and needed companions; a recommendation does not authorize the next stage. Missing required references stop that stage with the exact path; do not borrow another provider's copy. Ask user questions in Russian, preserving code identifiers and paths.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Verify actual selector/discovery and result collection; without a selector supply the full decoded role instructions and disclose host fallback. A task label selects no role. Inherit session model/reasoning; no automatic fork, separate filesystem or project-memory store is assumed. Read-only delegates return full reports to the parent, which persists them and makes decisions. Collect and validate every required final result before a verdict; notification, timeout or finished status is not a report. Optional analysis may run inline with loss of fresh review stated; independent verification gates remain UNVERIFIED without an independent result.

Honor exact authorized scope and existing consumer policy, including test restrictions. Reports, `CONTEXT.md`, `CONTEXT-MAP.md`, ADRs, decisions and project conventions are project-owned durable artifacts, excluded from kit update/teardown ownership. Resolve their paths and git policy from the project, preserve existing content, and confirm a new destination when none is authorized. Do not add empty document scaffolds. Never stage, commit, push, merge, deploy or publish; operator commands may be suggested as text. Commit/PR text stays English with no tool/model byline. Never access `.env*`, secrets, credentials, private keys/PEM or native auth/memory/chat/transcript stores without explicit target-specific authorization; exclude them from all searches and history-content reads and do not display values.

When a plan/card/spec was supplied, read its current scope, decisions and latest result before continuing. Keep progress, evidence, deviations and the first unfinished step in that artifact; append the full result before the final reply using [the work-log contract](../implement/reference/work-log.md). Resume from persisted state, rechecking changed inputs and preserving unchanged completed checks. The plan/card log is an additional authorized output alongside the skill-specific artifact below. Each missing observation stays UNVERIFIED with a concrete next check; chat is a copy of the durable result.

## Principle

`$audit-security` finds the holes after they're built; this skill prices them **before**, when a mitigation is one AC-line instead of a refactor. The method is an attacker's walk over the *design*: every new entry point, every trust boundary crossed, every data class touched — asked "how would I abuse this?" while it's still paper. Output is never advice — every threat lands as a spec AC, a plan step, or a **named accepted risk** with the user's sign-off.

## Phase 0 — Load context

Read `.agents/PROJECT.md` (Architecture, Integrations, Domain → roles), the installed `.agents/rules/_generic/code.md` + stack security rules, and the input artifact — an `$analyst` spec, a `$prepare` plan, or a described feature (The supplied input). Missing/TEMPLATE profile → fall back to the root `AGENTS.md` (read explicitly when needed) when it carries the architecture/integrations/roles (note you're running without a kit profile); STOP for `$bootstrap` first only if *neither* has them. Skim how the codebase *already* does auth/authz/validation (grep the enforcement points) — mitigations must reuse the house mechanism, not invent a parallel one.

## Phase 1 — Map the surface (the model)

For the feature, enumerate — a table each, cited against spec/plan items:

1. **Entry points** — endpoints, forms, webhooks, file uploads, CLI/jobs args, messages consumed. New AND changed.
2. **Trust boundaries crossed** — internet→app, app→DB, app→third-party, tenant→tenant, user-role→admin-surface. Each crossing is where validation/authz must live (`.agents/rules/_generic/code.md`).
3. **Data classes touched** — credentials/tokens, PII, money/ledger, user content, internal config. Class sets the stakes.
4. **Actors** — the role matrix from the spec, **plus the two the spec forgot**: the *unauthenticated stranger* and the *authenticated-but-wrong-tenant/role user*. Most real-world holes belong to those two.

## Phase 2 — STRIDE-lite walk

Per entry point, five questions — pragmatic, not ceremonial (skip a row only with a written "n/a — why"):

| Threat | The question at this entry point |
|---|---|
| **S**poofing | Who can call this pretending to be someone else? Is authn actually checked *here* (not just "somewhere upstream")? |
| **T**ampering | Which inputs reach state/queries/paths/templates? Mass assignment — can extra fields ride in? Is anything trusted that the client controls (IDs, prices, role fields, redirect URLs)? |
| **I**nfo disclosure | What does the response/error/log leak — other tenants' rows (IDOR), stack traces, existence oracles ("user not found" vs "wrong password"), secrets in logs? |
| **D**oS | What's unbounded — payload size, list length, fan-out, regex on user input, expensive query per anonymous request? Where's the rate/size limit? |
| **E**levation | Can a lower role reach a higher action via this path — direct object reference, missing per-object authz (not just per-endpoint), workflow-step skipping? |

Ground every YES/RISK in the artifact or codebase (`path:line` / spec item) — a threat with no concrete avenue is noise; this table feeds engineers, not compliance.

## Phase 3 — Abuse cases (the attacker's user stories)

Three deliberate inversions beyond STRIDE:

- **The hostile power user**: scripts the feature at 1000× — what breaks, what gets scraped, what costs money (per-request LLM/API calls behind a free endpoint)?
- **The curious insider**: same-tenant low-role user exploring — what do IDs enumerate to, what do "hidden" UI actions actually enforce server-side?
- **The supply path**: what enters from the third-party side — webhook forgery (is the signature verified?), uploaded file content (parsed by what?), callback/redirect URLs.

## Phase 4 — Land the mitigations

Every threat gets exactly one disposition — the table is the deliverable:

| # | Threat (entry, STRIDE) | Impact | Disposition |
|---|---|---|---|
| T1 | … | … | **AC** — add AC-n to the spec (falsifiable: "role X requesting object of tenant Y observes 404") / **Plan step** — with `Verify:` line / **Accepted risk** — user-confirmed, with why |

- Mitigations reuse the house mechanisms found in Phase 0.
- **Accepted risks are the user's to accept** — one batched Russian question through the available user-input tool listing them with your recommendation, never silently self-accepted (`.agents/rules/_generic/core.md`).
- Route the additions: back into the spec (`$analyst` numbering — append, never renumber) or the plan (`$prepare`); the artifact's stage gate should fail until the rows land.
- Offer to write the model to the Plans location (`<slug>-threat-model.md`) when the surface is big enough to outlive this session.

## Hard rules

- **Design-time only; read-only on code** — you change specs/plans, never source.
- **No threat without an avenue; no mitigation without a landing place** (AC / step / accepted-with-sign-off). A threat model whose findings changed nothing was theater.
- **The forgotten actors are mandatory**: unauthenticated + wrong-tenant walked at every entry point — that's where IDOR lives.
- **Per-object authz, not per-endpoint** — the elevation row always asks about the object.

## See also

- `$audit-security` — the post-build counterpart (code-level sweep); `security-reviewer` agent — diff-level check; `$analyst` / `$prepare` — where the mitigations land; `.agents/rules/_generic/code.md` — the explicitly routed floor.
