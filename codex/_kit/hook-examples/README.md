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

`policy.project.example.json` preserves the source customization library: local database deletion, truncation/overwrite, gitignored data-directory deletion, package-manager/server restrictions and live-operation ask. Select and adapt applicable arms into installed `.codex/hooks/policy.json`; never copy every example as policy. Replace placeholders with reviewed project patterns/commands. Both project_denials and project_ask return supported deny. fallback_ask is an independent optional source fallback, default false.
