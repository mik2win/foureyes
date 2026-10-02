# Skill authoring glossary

**Gate:** read from `$writing-skills` when deciding invocation class, rule-versus-skill placement or whether a claim is guidance or enforcement. Skip this glossary for an existing body edit with no vocabulary or boundary question.

**Skill:** reusable workflow or reference in `.agents/skills/<name>/SKILL.md`, with identity metadata and task instructions. Project facts come from the active project, not from examples in the kit.
_Avoid_: command, macro, prompt as interchangeable names; none describes the full workflow/resource contract.

**Invocation:** reaching a skill explicitly (`$name` or `/skills` in Codex CLI/IDE) or through implicit selection. Manual invocation policy disables implicit matching without granting writes or later stages. Reading a referenced rubric is composition, not execution of its orchestrator.
_Avoid_: trigger as a synonym for execution.

**Trigger:** the use case and boundary in `description` that help select the skill. Front-load the distinguishing request so a shortened listing still contains it.

**Invocation policy:** `agents/openai.yaml` → `policy.allow_implicit_invocation`. `false` retains explicit invocation; default `true` permits implicit selection. This controls selection, not filesystem, tools, risk acceptance or publication permission. Preserve existing class; primitive does not imply implicit eligibility.

**Instruction guidance:** prose directing reads, decisions, scope and output. Applicable `AGENTS.md`, a skill body and routed Markdown rules guide behavior; their presence does not prove OS enforcement.

**Rule routing:** an explicit `.agents/rules/INDEX.md` row stating when to read a Markdown rule, which repository-relative scope it covers and which reference is conditional. Re-evaluate on scope expansion. `paths:` is metadata, not a native loader. An unrouted rule is reported rather than silently loading the whole library.

**Hook guard:** an operator-activated event handler that checks or advises on the events and payloads it actually receives. Event coverage, trust and failure behavior must be verified; a guard is not a universal permission boundary or automatic approval.

**Runtime permissions:** effective filesystem/network controls and command-request policy in the current host/runtime. Distinct from prose rules and invocation policy. `.codex/rules/*.rules` is command execpolicy, never a storage format for naming conventions. Inheritance, overrides and actual harmless operations determine observed enforcement.

**Orchestrator:** a skill that coordinates phases, evidence and stage gates. It may compose a primitive's reference or recommend another workflow; a recommendation does not authorize chaining or dispatch. The parent owns decisions and report writes.

**Primitive:** a small reusable discipline with a bounded input/output. Its policy can be manual or implicit; callers may explicitly read it without changing policy or launching its workflow.

**Altitude:** whether an invariant belongs in a lean routed rule or an on-demand skill/reference. Relevant rules are read before the task/verdict; a directory of rules is never an always-on load requirement.
_Avoid_: level without naming what is being placed.

**Companion:** a supporting file linked by relative path from a skill or reference. Each non-asset companion names its consumer phase/mode, load condition and skip condition. Assets are output templates, not separately invokable skills.

**Profile:** project stack, architecture, commands, paths and domain facts in `.agents/PROJECT.md`. Missing or `profile_status: TEMPLATE` profiles fall back to applicable `AGENTS.md` facts, explicitly read as needed. A dependent operation stops when neither source has its required facts; vocabulary-only authoring may continue. The profile is reconciled project content, never an upstream wholesale replacement.
_Avoid_: config as a synonym for project facts; runtime settings live in `.codex/config.toml`.

**Durable artifact:** project-owned glossary (`CONTEXT.md`), context map, ADR, accepted decision, plan, design report, convention or authorized note. It survives sessions through explicit files and lies outside generic kit update/teardown ownership. Native memory/chat/transcript stores are not its backing store.

**Dispatch:** use of an available authorized role selector, or a disclosed host fallback carrying full decoded role instructions and a bounded brief. A task name is a label, not proof of role selection. Conversation inheritance does not create filesystem isolation.

**Collected result:** the actual final report read and validated by the parent, with coverage and evidence. Launch acknowledgments, notifications, completion flags and empty returns are not reports. Missing required results leave dependent verdicts UNVERIFIED.

**Listing budget:** runtime-specific space for initial skill identity/description/path listings. Documented limits and repository character counts do not prove actual host visibility or tokens. Measure the live set when exposed and state version/evidence; static and native acceptance are separate.

**Evidence level:** static syntax/artifact check, native parser acceptance, observed OS enforcement, activated runtime behavior or an actual end-to-end workflow. PASS at one level does not close an unobserved higher level; use UNVERIFIED or UNSUPPORTED precisely.
