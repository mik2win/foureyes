---
name: writing-skills
description: "Author or edit Codex skills: discovery descriptions, invocation policy, explicit rule routing, companion gates and durable output contracts. Use for skill authoring or a rule-versus-skill decision; skip ordinary project implementation and design work."
---
# Writing Codex Skills

A skill carries reusable discipline; project facts come from the active project. Keep its trigger precise, its scope bounded and its output usable by the next workflow. This is an authoring reference, read-only until the user authorizes specific skill changes. Read [GLOSSARY.md](GLOSSARY.md) when deciding invocation class, rule-versus-skill placement or enforcement terminology; skip it for a body edit with no such question.

Read a close peer before inventing a shape: `analyst`/`prepare` for planning, `refactor`/`test` for verification, `codebase-design` for a reference. First name the closest existing skill and the request that distinguishes this one. If the distinction cannot guide selection, extend the existing interface. Reuse existing modules and helpers before adding abstractions; reducing textual duplication alone does not justify a shared provider generator.

Before substantive edits, read applicable `AGENTS.md`, `.agents/PROJECT.md` and `.agents/rules/INDEX.md`, then the baseline and rows for authoring and the actual file scope. Re-read matching rules when scope expands. Missing or `profile_status: TEMPLATE` profile → use applicable AGENTS facts and report missing facts only where a step needs them. Authoring a self-contained reference can proceed without stack facts. Never hardcode another project's architecture or commands.

User instructions and existing authorization take precedence over skill guidelines. Write only the authorized files. Never stage, commit, publish, deploy or change home/trust/native memory configuration. Never access environment files, secrets, credentials or private keys without explicit task/target authorization; exclude them from searches and fixtures. Commit/PR text is English, user questions are Russian, authorship fields belong to the user or are omitted. Keep human-facing Markdown paragraphs on one line.

## Metadata and invocation

Use supported identity metadata in `.agents/skills/<name>/SKILL.md`. Match `name` to the directory and write a concise description that leads with the actual use case, then the nearest likely misroute. Detailed steps, safety gates and outputs belong in the body. [Official skill format and invocation](https://learn.chatgpt.com/docs/build-skills).

```yaml
---
name: reconcile-invoices
description: "Reconcile invoice totals against payment records. Use for reconciliation discrepancies; skip invoice rendering and payment submission."
---
```

The body states input, output, write scope, dependencies and stopping condition. The supplied input is task data, not an interpolated shell command; do not assume a `$ARGUMENTS` macro exists. Explain the empty-input route: choose a documented default only where the workflow defines one; otherwise ask the missing scope in Russian before dependent work.

Set explicit invocation policy in the companion `.agents/skills/<name>/agents/openai.yaml` when a workflow must be manual:

```yaml
policy:
  allow_implicit_invocation: false
```

`false` prevents implicit selection while explicit `$name` remains available; the default is `true`. FourEyes preserves each existing skill's invocation policy; do not infer eligibility from being a reusable primitive. A change of invocation class is a deliberate authoring decision. Policy loading must be checked on the actual runtime; YAML parsing alone does not establish discovery. [Invocation policy](https://learn.chatgpt.com/docs/build-skills).

Optional UI fields live in `interface`, separately from the skill description. Preserve existing `policy` and `dependencies` when editing UI; do not regenerate a file in a way that discards them. Example with optional interface metadata:

```yaml
interface:
  display_name: "Reconcile invoices"
  short_description: "Compare invoices with payment records"
  default_prompt: "Use $reconcile-invoices to review these discrepancies."
policy:
  allow_implicit_invocation: false
```

Declare an MCP dependency only when the workflow needs a server actually available in its target environment; do not invent connectors, tool names or grants. For directory publication, check the separate package requirements, including required interface fields and its 1,024-character description limit. Those package checks are not a universal local Codex truncation threshold. [Package metadata validation](https://developers.openai.com/plugins/deploy/submission-errors).

Keep native metadata distinct from prose dependencies. Claude `disable-model-invocation`, `allowed-tools`, `effort`, `context: fork`, `skills:` preload and `memory: project` are not interchangeable Codex controls. Describe needed capabilities and scope in instructions; verify actual tool schemas and effective permissions before use. Do not turn an instructional tool list into a claim of enforced least privilege.

An orchestrator may explicitly compose a primitive's reference or recommend a manual skill. Reading a rubric authorizes no edits or orchestration. An available skill, selected policy, recommendation or installed role never authorizes a later stage. If the required installed skill or companion is missing, name the path and stop the dependent stage; do not create a stub or substitute another provider's file.

## Discovery and context budget

Codex's initial listing carries name, description and path. Current documentation gives it at most 2% of the model context window, with an 8,000-character fallback when the window is unknown. Descriptions may be shortened and entries omitted with a warning; full instructions are still read on selection. These are listing behavior, not a quota on workflow bodies. [Documented listing budget](https://learn.chatgpt.com/docs/build-skills).

Measure the actual installed/discovered set for the current host and version: name count, policy class, description characters and any exposed truncation/omission warnings. Repository totals and character counts are static estimates, not live context tokens or evidence of loaded policy. If the host exposes no listing measurement, mark it runtime-dependent/UNVERIFIED. Recount on additions or policy changes; include external skills and duplicate names only when actually visible. Do not access native transcripts/auth stores to infer a budget.

Front-load the distinguishing scenario and shorten redundant wording before splitting a workflow. Check a new name against the exposed selector; duplicate names are not merged and cannot be assumed to select the desired file. Use an unambiguous name or explicit path and preserve established names unless a rename is authorized. Do not import Claude context commands, protected-built-in assumptions, character knobs, omission order or reattachment token counts as Codex behavior.

Put scope, stage gates, output and write target before long phase bodies. Use companions for conditional detail, each with a load and skip gate. Persist progress and pending checks in the active artifact; compaction and native memory are not the resume contract. Read `.agents/docs/codex-runtime.md` only for runtime-specific authoring questions.

## Rule versus skill

- **Rule:** a lean invariant for a named task/file scope. Add an explicit row to `.agents/rules/INDEX.md` with the reading condition, repository-relative scope and any on-demand reference. `paths:` metadata alone does not load Markdown. Keep the baseline small; the full library is never an always-on requirement.
- **Skill:** an on-demand workflow or substantial reference, with a recognizable input and output. Give each companion a reason to be read and a condition for skipping it. Use existing tools; a script is justified by repeated deterministic mechanics, not by a desire for more files.
- **Permission:** runtime filesystem/network/command controls, separate from both. `.codex/rules/*.rules` governs command requests; it is not where prose conventions or project naming discipline belong. Hooks are activated guards with event and coverage limits, not a replacement for permission profiles.

Ask whether the invariant must apply on every relevant edit, or whether a caller needs a workflow/reference for a particular task. If a rule grows heavy, retain the lean decision/pointer in the routed rule and move conditional examples to a skill companion only when the saved reading justifies the maintenance cost. Distill project conventions into project-owned rules and routes; never silently promote them into generic kit defaults.

## Workflow and artifact contracts

- **Project context:** facts, commands, layers, integrations and paths come from the profile, applicable guidance and actual code. Verify decisive claims. `CONTEXT.md` provides vocabulary; read it when present. A missing glossary or ADR directory is not a reason to scaffold empty docs.
- **Progressive reads:** relative companion links resolve inside the installed bundle. Each non-asset companion opens with consumer phase/mode, load condition and skip condition. An existence check proves delivery, not that a model loaded the right file.
- **Decision gates:** make scope and proposed changes reviewable before a required batch/choice gate. Preserve existing user authorization; a specifically requested single-target change needs no repeated permission. Scope expansion, destructive deletion, risk acceptance and publication retain their actual authorization boundaries.
- **Durable results:** preserve US/AC and Verify obligations, exact progress, deviations, checks and Resume in the active plan/card/spec. Use [the work-log contract](../implement/reference/work-log.md) when supplied a planning artifact. Restore from that artifact rather than earlier chat; rerun only stale affected checks.
- **Project ownership:** glossary, context map, ADRs, design reports, accepted decisions and project-specific conventions belong to the project. They are not kit update, teardown or migration overwrite targets. Do not replace accepted ADR substance; supersede through a new record.
- **Output:** include observed evidence, scoped coverage, limitations and next action. Cross-reference the closest adjacent skill without silently invoking it. Keep hard rules for non-negotiable workflow constraints; pure references may use an editing checklist instead.

Read `.agents/docs/agent-failure-modes.md` when diagnosing a likely executor failure, and `.agents/docs/prompt-patterns.md` when choosing its structural remedy; skip both for a routine metadata correction. Use a bounded evidence gate, ledger row or explicit missing-result state where a failure would otherwise be invisible. Match specificity to the risk and leave reasonable implementation choices open.

Kit guidance states reusable ideas in operational language, with trigger, threshold and action. External research notes stay outside the shipped payload; do not insert source anecdotes, implementation history, temporary validation exceptions, machine-local paths or development bylines into product examples. Functional plans, tests and role collaboration remain legitimate consumer workflow artifacts.

## Delegation and runtime contracts

Read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md` before authorized dispatch. Verify the real role selector and final-result mechanism. A host task name does not select TOML; without a selector supply full decoded role instructions and disclose the fallback. Inherit model/reasoning by default. Read-only roles return full evidence to the parent; the parent writes reports and decides. An authorized isolated writer needs actual instruction inheritance, owned paths, permitted commands and checkout preflight.

Collect every required final report and validate its coverage and load-bearing citation before a verdict. A notification is not a report, a shared filesystem is not isolation, and a parent's self-review cannot pass an independent gate. An unavailable independent check stays UNVERIFIED. Native memory, automatic rule loading, tool stripping and forked skill execution must never be inferred from source metadata. Use durable authorized project notes or an active plan; never scan native memory, chats or transcripts for recovery.

## Behavioral validation

A wording change meant to alter behavior is a hypothesis. Choose the smallest realistic request that exposes the failure and state observable success before tuning. Validate only within authorized resources and side effects; an artifact-only contract walkthrough does not prove first-action behavior or native discovery. Actual model calls and external services need their own task authorization.

1. Run a no-guidance control when behavioral evaluation is authorized. If the failure is absent, prefer removing unnecessary instruction over tuning it.
2. Repeat variants enough to expose variability, report sample counts and uncertainty, and distinguish a possible success from reliable compliance. A few runs cannot resolve a small improvement.
3. Inspect actual actions and artifacts, not just headings or forbidden-token counts; count missing output as a failed/unverified run.
4. Vary one instruction at a time and record interpretation variance as well as success rate. Keep losing variants in local authoring notes so the next edit does not repeat them.
5. Use user-shaped prompts that do not reveal the entity or tool the workflow is meant to discover. Hold back a case from tuning and check it before claiming improvement.

Test scripts through meaningful consumer behavior: preserved files, matched scope, conflict handling, complete output or recovery. Do not write a second implementation disguised as a test, or add permanent infrastructure merely to count words in guidance. Use existing validators for syntax; test enforcement and model behavior separately. Adopt stronger wording only for an observed failure or a concrete correctness/authorization invariant, without inheriting another provider's historical experiment as evidence.

## Editing checklist

- [ ] Name matches the directory; description distinguishes the real request from the nearest neighbor.
- [ ] Supported metadata and valid YAML; existing invocation policy preserved or intentionally changed. Manual workflow uses `agents/openai.yaml`, not Claude flags.
- [ ] Input/empty case, output, owned write target, stage gates and absent-dependency route are explicit.
- [ ] Profile/TEMPLATE fallback is proportional to needed facts; actual project facts never come from examples.
- [ ] INDEX routing and scope-expansion rereads are explicit; no automatic `paths:` loader or full-library preload claim.
- [ ] Every required installed link and bundle resolves; missing targets are errors, never allowlisted exceptions.
- [ ] Companions have load/skip gates; substantial conditional detail is not duplicated in the entrypoint.
- [ ] Permission, hook, invocation, role dispatch and guidance claims are distinct; live schemas/inheritance/results are checked where required.
- [ ] Durable artifacts and authorized user changes are preserved; Resume works from the artifact without native memory or prior chat.
- [ ] Behavioral changes have an observed failure rationale or authorized evaluation; static walkthroughs remain separate from model/native results.
- [ ] Listing measurements state host/version and evidence level; counts are current or runtime-dependent, never inherited historical figures.
- [ ] Catalog/layout/router edits follow authorized repository registration scope and bilingual documentation policy. For a rename/delete, search permitted consumers and fix stale routes; do not broaden scope silently.
- [ ] All new product examples are free of development history, bylines, secrets, temporary fixtures and validation exceptions.

## See also

- [GLOSSARY.md](GLOSSARY.md) — invocation, routing, guidance and enforcement vocabulary.
- `$which-skill` — the workflow router; update its catalog when adding or renaming a registered entry within authorized scope.
- `$distill` — mine project conventions and install explicit routes; `$domain-model` — project terminology and decisions.
- `$codebase-design` — reuse, seam and interface discipline; `.agents/docs/codex-runtime.md` — runtime boundaries.
