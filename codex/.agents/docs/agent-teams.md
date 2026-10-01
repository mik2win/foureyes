# Agent teams and file-based waves

The source Claude agent-team feature has no assumed Codex equivalent. Read [codex-runtime.md](codex-runtime.md) before adapting coordination. Native subagents and host collaboration are different surfaces; neither automatically provides a shared task list, plan approval or a `TaskCompleted` gate.

Keep the portable wave model: an overview and per-task plan files, checked dependencies, pairwise-disjoint Owns sets, serialized shared edits, and verification before handoff. Live messages are useful only after their decisions are folded into these files. A role or task launch does not authorize parallel source mutation.

Before adopting a runtime coordination feature, verify actual discovery/selection, guidance inheritance, file isolation and result collection on harmless fixtures. Preserve the same gates and durable evidence. Do not enable undocumented flags or copy credentials into worktrees. Claims of automatic team parity remain UNVERIFIED.
