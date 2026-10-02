---
name: mr
description: "Prepare an English GitLab merge request title, description and operator commands for the current branch. Use for MR preparation; push/publication/merge remain operator actions. Skip commit drafting."
---
# Prepare a GitLab merge request

Input: optional target branch; empty input uses the verified repository default for PR or main for MR only when that branch exists. If the target is unknown, ask in Russian. Output: selected target, branch summary, English title/description, observed test evidence and exact operator commands. Read-only Git and permitted diff reads suffice; no MCP publication, push, merge or force-push.

1. Read `.agents/PROJECT.md`, applicable AGENTS guidance and rules INDEX baseline/relevant rows. A missing/TEMPLATE profile permits preparation from existing repository facts; ask only for facts needed here. Read status and current branch; a dirty tree requires scope clarification before a request claiming committed readiness. Exclude secret paths from all content reads.
2. Read the selected target-to-HEAD log and scoped diff/stat. Understand the entire branch, separate observed results from unverified tests and honor the profile's ticket convention. Do not invent tickets or default remote facts.
3. Check whether an upstream exists through read-only Git. When absent, print `git push -u origin HEAD` for the operator; do not execute it. Confirm the target remote from repository facts, without displaying credential-bearing URLs.
4. Write the English title from the actual change. Write the description with a short Summary, notable Changes and Test plan, using real newlines and one paragraph per line. No internal plan/research identifiers, authorship bylines or unsupported test claims. The user is the author.
5. Provide the exact `glab mr create` command with the selected target and title, using --body-file with an operator-selected file containing the exact reviewed description. Publication through a CLI or a connected GitLab tool remains an operator action. Do not claim a request URL unless the user supplies the actual result.

Stop after preparation. Never stage, commit, push, publish, merge or force-push. An invocation is not authorization to bypass the project's publication policy.
