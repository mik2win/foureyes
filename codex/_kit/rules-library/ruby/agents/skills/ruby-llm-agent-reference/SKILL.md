---
name: ruby-llm-agent-reference
description: Worked examples for building LLM/agent features in Ruby — prompt construction, tool/ function calling, structured output, retries/guardrails, token handling, and testing. CONSULT when implementing or reviewing agent/LLM code (files matching *agent*/*llm* or config/prompts) and you need the idiomatic example. Reference loaded on demand — the routed rules live in the `llm-agent-practices` rule.
---
# LLM agent practices — worked examples

## Context and action scope

Read applicable AGENTS guidance, .agents/PROJECT.md and the project rules INDEX baseline plus the selected pack rows. If the profile is missing or TEMPLATE, use verified guidance and safe source evidence; name missing facts before a dependent step. Read CONTEXT.md when present. Re-read relevant rows when the task/file scope expands; paths metadata does not load rules automatically. Use actual project roots and accepted conventions; examples do not establish architecture, versions, installed gems or commands. Resolve conflicting pack conventions through the accepted INDEX decisions before a verdict or edit.

Use the supplied task text/path as input data, never shell interpolation or a runtime macro. Ask unresolved scope questions in Russian; existing authorization covers the stated work. Use available read/search/edit capabilities with effective host permissions. Never access environment files, credentials, private keys/PEM, secret stores or database/connection settings without explicit authorization for that task and target. Prefer sanitized evidence; report suspected leaks by location only. Examples authorize no package installation, tests, linters, generators, server starts, migrations, database commands or remote calls. Never stage or commit. Return the complete result directly; no automatic fork, tool restriction or isolation is implied.

Read-only reference: consult only the addressed topic, return the relevant pattern and version/project limitations, and skip companions when rules suffice. Reading this reference grants no edits or workflow execution. Use the current task as the topic when no separate input is supplied. If no topic can be determined, ask for it in Russian before loading companions.


Companion to the `llm-agent-practices` rule. For worked examples (prompt patterns, tool use, structured output, guardrails, token handling, testing), read [references/llm-agent.md](references/llm-agent.md) in this skill's folder.
