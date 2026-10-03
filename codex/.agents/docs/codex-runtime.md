# Codex runtime contract

This file is explicitly read through the AGENTS entrypoint. It describes the FourEyes interfaces, not a promise that the current host implements every Codex CLI feature. Re-check the installed version and live tool schemas before using runtime-specific steps.

## Instructions and native ownership

Installed `.agents/PROJECT.md` holds project facts (schema version 1); `.agents/rules/INDEX.md` routes Markdown bodies; `.agents/docs/` and `.agents/schemas/` are explicit references. `.agents/skills/<name>/SKILL.md` is the repository skill location. `.codex/` holds native configuration, agents, hooks and executable command policy. `.agents/rules/*.md` and `.codex/rules/*.rules` are separate layers.

Codex discovers AGENTS along the root-to-cwd chain, choosing override before ordinary guidance per directory. Markdown references require a read; `paths:` is not a loader. Activation reporting must list project overrides/nested guidance, cwd, missing references and context-size truncation when observed. Do not read home stores to produce that report. [Official instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

Review tasks read [review-output.md](review-output.md); it is a report format, not a native output-style setting. Long-form references load only when INDEX or a workflow names them.

## Permission templates

The source config template becomes project `.codex/config.toml` only through reviewed lifecycle reconciliation. Rendering binds `foureyes-workspace` to the selected installed project root so nested native cwd changes retain ancestor guidance and protected project paths; `foureyes-readonly` inherits that root and narrows workspace access. The source template contains no consumer path. Re-run reviewed lifecycle update after moving the project or changing host platforms; inspect root bindings before starting a session. The project layer requires trust; this kit never writes trust/home configuration. [Configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).

Filesystem access stays limited to runtime paths, the bound workspace and writable `:tmpdir` for tool caches. macOS rendering adds read-only `/Library/Developer/CommandLineTools` for Apple Git; other toolchain locations need explicit reconciliation. Shell commands use the project-owned `.codex/gitconfig` through `GIT_CONFIG_GLOBAL`, with system Git configuration disabled through `GIT_CONFIG_NOSYSTEM`. Home aliases, filters, includes, credential helpers and system settings are therefore not inherited; put only reviewed, secret-free project settings in that file. Existing project Git settings are preserved. Reconcile host environment include filters if they remove those variables. No global command `allow` is added.

Bootstrap/migration/update offer a [text permission conversation](permission-choices.md) before policy changes. The owner can choose workspace and path restrictions, network mode and host rules, intended remote operations and additional guidance. A network-on choice activates the domain proxy; remote read-only intent is not enforced by domain filtering. Reviewed choices persist through update; a request to keep current policy retains local settings. Native activation and managed-host restrictions still need separate checks.

Filesystem grants, command networking and escalation are distinct controls. The template disables command networking and uses `approval_policy = "on-request"`. Permission profiles do not compose with legacy `sandbox_mode` settings: an inherited legacy setting can make the template ineffective. Confirm the effective profile before claiming enforcement. Deny glob depth is bounded on some platforms; new/deeper files and aliases need platform probes. No portable complete secret isolation is claimed. [Permission profiles and limits](https://learn.chatgpt.com/docs/permissions).

Network domain filtering needs an active proxy when enabled. The template grants no domains. Hosted search, connectors, MCP, browser, service traffic and approved escalations have separate controls; command-network denial does not constrain them. Do not transfer credentials or client connections as project policy.

Native `.rules` govern outside-sandbox requests: `forbidden` rejects, `prompt` asks, `allow` bypasses approval. FourEyes ships no `allow`. A broad interpreter/file-reader prefix would grant outside-sandbox execution, not safe sandbox access. Prefixes do not cover every Git flag, alias, script, API or executable path; a rule-parser match is not an in-sandbox VCS denial. Guards need separate activation and coverage evidence. Source tool-specific restrictions without an established equivalent remain UNSUPPORTED; VCS/secret guard delivery remains UNVERIFIED until tested. [Command rules](https://learn.chatgpt.com/docs/agent-configuration/rules).

| Source permission family | Template mapping | Residual limit |
|---|---|---|
| Read workspace, file-reader/history allowlists | Scoped filesystem grants; no outside-sandbox command `allow` | Native tools/host channels need their own policy |
| Read denial for environment, PEM and credentials names | Workspace deny patterns, including recursive credential subtrees | Filename families are not a content classifier; actual target/platform enforcement must be verified |
| Root destructive deletion | Conservative `rm` outside-sandbox prohibition | In-sandbox commands, wrappers and other deletion tools require the guard; no equivalent universal shell denial claimed |
| Git add/commit/merge/push | AGENTS suggest-only invariant plus canonical forbidden prefixes | Flags, aliases, Git APIs and in-sandbox delivery remain a guard/integration gate |
| Skill allow entries | Local discovery and explicit workflow-stage authorization | No source tool-permission equivalence; invocation policy is authored with each skill |

A directory deny glob requires a corresponding descendant pattern to protect its contents; the template includes both. Check effective project configuration and actual harmless read/write/network operations on the target runtime before relying on enforcement. Explicit CLI overrides do not establish trusted project-layer loading or host enforcement.

## Native and host tools

| Workflow need | Native interface / host adaptation | Actual limit |
|---|---|---|
| Read/search/edit | Use the tools and schemas exposed in this session | Tool names and patch payloads vary; never invent Read/Edit/Bash availability |
| Skills | Local `$name` / `/skills`; read named references explicitly | Invocation does not authorize later stages; Claude `allowed-tools`, `context: fork`, `effort` are not native enforcement |
| Role dispatch | Sixteen `.codex/agents/*.toml` roles; read [agent-dispatch.md](agent-dispatch.md) before dispatch | Check actual discovery/selector; `task_name` does not select TOML; fallback supplies full decoded role instructions |
| Delegated results | Use available wait/result/message mechanisms and consume final output | A launch ID or notification is not a collected result; limits/authorization come from the live host |
| Read-only work | Explicit role prohibition plus effective sandbox | Shared filesystem and inherited live policy do not prove per-role isolation |
| Durable state | Active plan, project notes and explicit handoff | No Claude project-memory import, automatic reinjection or transcript-store access |
| Hooks | Definitions under `.codex/`, dependencies installed locally, operator-reviewed activation | [Hook contract](../../.codex/hooks/README.md): verify native delivery/activation; no auto-allow or unsupported `ask` |

The role files define name/description/developer_instructions only; required rubric reads remain explicit. Do not invoke absent dependencies. Model and reasoning resolve through explicit spawn values, existing agent defaults and parent selection; the kit adds no overrides. Sandbox/approval settings inherit too, with parent live overrides reapplied; read-only bodies do not prove enforced isolation. Native discovery/selection/child inheritance/results remain UNVERIFIED until observed. The dispatch reference owns fallback, writer preflight and result collection; hooks do not select roles or collect reports. Hooks ship with OFF automation gates; formatting/verification/board execution requires reviewed optional wiring, the corresponding `.codex/hooks/automation.json` opt-in and exact profile commands. Hooks do not request expanded permissions or authorize a command. Native activation still requires normal project trust and operator review through `/hooks`. [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [skills](https://learn.chatgpt.com/docs/build-skills), [hooks](https://learn.chatgpt.com/docs/hooks).

## Evidence and activation

| Level | What it establishes |
|---|---|
| Static | Links, metadata, schemas and portable paths are structurally valid |
| Native parser | This installed version accepts TOML/profile or Starlark syntax and resolves tested requests |
| OS probe | The specific sandbox denies/allows an actual harmless operation, including tested aliases |
| Runtime activation | Trusted project layer, loaded guidance, native discovery and hook delivery in a real session |
| End-to-end | A real workflow met its stage gates and output contract |

Report PASS, FAIL, UNVERIFIED or UNSUPPORTED per capability. Keep parser success separate from OS enforcement and model behavior. For missing enforcement, state the affected promise and stop relying on it. Verify activation on the actual assembled installation.

Activation report interface for lifecycle/integration: runtime/version/cwd; chosen AGENTS chain and shadowing; resolved profile/config origin and legacy conflicts; command-rule loading; skill/agent discovery; hook trust/dependencies/opt-ins; evidence level and unresolved gates. Report only safe facts, never auth/session values or a raw effective-config dump. Installation does not silently change these controls.
