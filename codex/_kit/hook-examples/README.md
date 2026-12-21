# Optional hook examples

All examples are OFF in the baseline. Append the selected JSON event entries to installed `.codex/hooks.json`, preserving other entries; then enable the corresponding boolean in `.codex/hooks/automation.json` and review through `/hooks`. [The hook contract](../../.codex/hooks/README.md) lists required profile commands and dependencies.

| Example | Gate | Dependency / status |
|---|---|---|
| hooks.format.example.json | format | Exact profile format command with unquoted `{path}` |
| hooks.verify-stop.example.json | verify | Exact profile lint/test:targeted commands; warn-only |
| hooks.board.example.json | board | Installed `.agents/tools/lint-board.py` plus profile board commands; existing SessionStart already gates the status banner |
| hooks.skill-hint.example.json | skill_hint | Installed skill metadata; optional selected synonyms |
| hooks.stop-notification.example.json | stop_notification | macOS osascript; native desktop delivery UNVERIFIED |

Notification and Elicitation are UNSUPPORTED in the checked Codex event inventory. They have no executable examples here. Optional Stop notifications have their own gate and do not migrate native notify configuration. Multiple Stop/PostToolUse examples append independent entries; they never replace one another.

`policy.project.example.json` uses the current operation-policy schema: anchored `command_denials` for actual invocations, exact `operator_make_targets` and project-relative `protected_data`. Select only applicable entries. Database-file mutation and outside-project deletion are guarded independently; do not recreate blanket text regex checks or unsupported PreToolUse ask responses.

`global_guard.py`, `guard-bash-global.sh` and `guard-patch-global.py` are optional personal-hook adapters. They require the exact same reviewed `request_policy.py` and `shell_input.py` as the project guard. Personal activation requires explicit owner authorization and normal hook review; lifecycle does not modify home hooks or trust storage. Their process root comes from event cwd and its nearest repository ancestor, and the native filesystem profile remains the external-write boundary.
