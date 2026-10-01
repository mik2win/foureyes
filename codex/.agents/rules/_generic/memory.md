---
description: Explicit project-note discipline; no native Claude memory-store equivalence.
paths:
  - ".codex/agents/**"
  - "**/*handoff*.md"
---

# Memory discipline — explicit notes

Codex does not inherit the source kit's `memory: project` store or auto-memory contract. Read [the runtime contract](../../docs/codex-runtime.md) before persisting state. Native stores, chats and transcripts are outside kit ownership and are never imported or scanned for this workflow.

When the user authorizes project notes, use the profile's existing location and format. Keep one fact per entry, a relevance index when the store needs one, and stable `file::symbol` citations. Record observations not cheaply re-derived from code, absolute dates for time-sensitive facts, and the condition that retires each lesson. Update rather than duplicate; mark contradicted notes stale and reconcile within the authorized scope. Recalled facts require current verification.

Patterns seen twice in separate sessions may become durable lessons; a single sighting stays an explicit candidate with a prune condition. Report every note write with its path and reason. Keep entries short: rule, why, how to apply and recent evidence. Recurring, sanctioned and method lessons can be indexed separately, with occurrence counts; repetition is an input to `$retro`, not a reason to accumulate prose forever.

Transient work belongs in the active plan or handoff: current step, modified files, checks, branch state and open decisions. A role's instruction to remember is intent, not evidence of an available store. If no authorized location exists, return the lesson in the report and state that it was not persisted.
