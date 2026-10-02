# Codex hook contract

This payload adapts all nine Claude shell handlers and the synonym example. Event shapes follow the [official hooks documentation](https://learn.chatgpt.com/docs/hooks), checked against codex-cli 0.159.3 on 2026-10-02. Direct fixtures validate installed handlers and their event-specific output shapes; native delivery and activation remain UNVERIFIED. No native transcript format is used.

## Inventory and event outputs

| Source handler | Codex port / decision | Wiring default | Output |
|---|---|---|---|
| sessionstart.sh | Native SessionStart port; branch/recent commit/dirty summary/ahead count; optional board status | ON after trust | JSON hookSpecificOutput: SessionStart/additionalContext; silent `{}` without Git state |
| guard-bash.sh | Native PreToolUse guard for canonical Bash and apply_patch; command policy and resolved patch paths | ON after trust | JSON PreToolUse/permissionDecision: deny + reason/operator action; `{}` continues normal policy |
| guard-secrets.sh | Native PreToolUse patch-added-content scan; high-signal labels only, never echoes content | ON after trust | systemMessage warning, exit 0; advisory |
| precompact.sh | Documented replacement: durable plan/handoff plus PreCompact warning; no presumed reinjection | ON after trust | systemMessage only, exit 0 |
| subagent-stop.sh | Native SubagentStop event-message heuristic; missing message skips validation | ON after trust | systemMessage only, exit 0; no continuation/block |
| format-file.sh | Opt-in PostToolUse formatter; exact format profile command, no guessed formatter | OFF | systemMessage on failure, exit 0 |
| lint-board.sh | Opt-in PostToolUse board report; patch path filter; installed provider-aware helper required | OFF | systemMessage only, exit 0 |
| verify-stop.sh | Opt-in Stop lint/test:targeted checks on a dirty tree; stop_hook_active skips retries | OFF | systemMessage on failure, exit 0; no continuation/block |
| skill-hint.sh | Opt-in UserPromptSubmit metadata scoring, two candidates, manual policy preserved | OFF | JSON UserPromptSubmit/additionalContext; advisory |
| skill-hint.synonyms.ru.example | Optional adapted data example; copy selected entries into skill-hint.synonyms explicitly | Inactive example | Unicode casefold; 2+ space delimiter preserves multiword stems; existing domain terms are optional vocabulary, never project policy |

Source Notification and Elicitation examples are UNSUPPORTED and have no runtime registrations. The optional macOS Stop notification is a separate handler/example with its own OFF `stop_notification` gate; no notify settings or home connections are imported. Its direct command is harmless fixed text, but actual desktop delivery remains UNVERIFIED. No PermissionRequest auto-allow hook ships.

## Inputs and path handling

Command hooks consume one JSON object on stdin. Require the event's absolute `cwd`; the installed root is derived from the local helper's location. Canonical tools are `Bash` and `apply_patch`, both carrying `tool_input.command`. An explicit Bash `tool_input.workdir`/`cwd`, when a host preserves it, resolves from event cwd; otherwise the documented event cwd is used. Legacy `.workspace.current_dir`, `file_path`, `content` and `new_string` are not accepted as tool substitutes.

Hook command strings ascend from session PWD to the nearest installed handler, so subdirectories, spaces, non-Git projects and independent worktrees need no source checkout. The handler validates that event cwd is inside its own installed root. Nested independently installed kits use the nearest copy; native layer selection/shadowing still needs an activation report. Missing policy installation returns supported exit 2; Python/import/config/input failure returns a supported JSON denial, not an unhandled hook error.

The patch parser separates Add, Update, Delete and Update/Move. Both source and destination are checked; added text cannot become an operation header. Relative paths resolve from event cwd, not a guessed repository directory. Check lexical names and existing symlink resolution before reads; no secret-path contents are opened. Protected edit targets mirror S03: outside root, secret/key/credential path families, root AGENTS/AGENTS.override, `.git`, `.codex`, and `.agents/{skills,rules,docs,schemas,tools}`. These are designated policy violations; content scanning remains advisory. Format selects surviving Add/Update/Move files and skips Delete.

Bash is classified as request text, never evaluated by the guard. Git global flags/executable paths, VCS suggest-only, destructive SQL, recursive root/home deletion, remote hard reset and clean -x/-X receive explicit denial. Stash drop/clear and configured source project ask arms receive deny plus an operator command template. Optional fallback ask covers hard reset, checkout --/., restore and clean; `fallback_ask` defaults false to preserve source defaults. Read-only Git remains permitted by this guard. Configure `policy.json` project_denials/project_ask as arrays of `{pattern, reason, operator_command}`; both arrays deny, and invalid arms deny validation. Commands are templates with placeholders, not an echoed raw request. User/host restrictions still take precedence.

Coverage limits: this is a conservative shell-string heuristic, not a shell interpreter. False positives inside quoted prose are possible. Aliases, Git config aliases, generated/encoded scripts, dynamically expanded paths/globs, interpreter/API writes, alternate MCP tools, `write_stdin` input and tools opting out of hooks are not universally covered. Shell protected-path checks cover explicit rm operands only. Symlink checks cover existing paths at handler time, not a later race or a symlink created during the command. Native filesystem/command policy and instructions remain separate layers; passing a handler does not grant permission. Timeouts/process termination or a broken launcher can still fail a native hook without denial; direct failure fixtures establish only the handled cases.

## Opt-in and dependency contract

Install all `.codex/hooks/` files and `.codex/hooks.json` together. Helpers `common.py`, `policy.py`, `advisory.py`, `skill_hint.py` and `dispatch.py` live inside the installed hook directory. Bash, Python 3.9+ stdlib and ordinary read-only Git are the only baseline runtime dependencies; no jq, Perl, source checkout or global scripts. Python bytecode writes are disabled. Windows command delivery remains UNVERIFIED and needs Bash or a separately reviewed commandWindows adapter.

`automation.json` uses literal JSON booleans: format, verify, board, skill_hint and stop_notification default false. Existing source environment knobs are replaced by this project-local file; no environment opt-in or external synonym path is imported. Parse errors produce an advisory warning without launching automation.

Optional JSON examples live in `codex/_kit/hook-examples/` in the release. Append selected event entries to the existing installed hooks.json arrays; never replace an array or duplicate the existing SessionStart banner. Then explicitly set the corresponding automation gate to true. Wiring alone does nothing. Gates alone do not register missing optional events. Review the changed exact definition through `/hooks`; installation or these edits never store trust automatically.

| Opt-in | Exact profile Commands / dependency |
|---|---|
| format | `format` with one standalone unquoted `{path}`; handler inserts a shell-quoted absolute path; no fallback commands/network install |
| verify | `lint` and/or `test:targeted`; absent/n/a entries skipped; read-only Git dirty-state probe |
| board | S12-installed `.agents/tools/lint-board.py` plus exact `board:status` and `board:lint`; no source `tools/` fallback; session banner status uses the existing SessionStart registration |
| skill_hint | Installed `.agents/skills/*/SKILL.md`; optional local `.codex/hooks/skill-hint.synonyms`; thresholds in automation.json |
| stop_notification | macOS `osascript`; fixed message; separate event wiring and gate; desktop delivery pending |

Commands are parsed only from the profile's `## Commands` table (schema version 1). `n/a`, unresolved angle-bracket placeholders, malformed/duplicate rows or missing commands cannot enable an implicit default. Before launching an opt-in command, the handler applies the same Bash/project policy classifier and rejects explicit secret-path tokens; policy failure skips automation with an advisory warning. These checks share the shell heuristic's coverage limits. Use ordinary project-authorized formatter/check/report commands only; opt-in is consent to run those exact commands automatically, never consent for deploy, publication, destructive operations, secret access or expanded sandbox privileges. These local commands run as hooks and do not provide a replacement tool approval flow. Outputs of failed commands are not echoed; diagnostics name the failed check, avoiding accidental token disclosure. Successful board output is a bounded trusted local report; keep that report secret-free.

Board PostToolUse runs only after a patch touching RUN-ORDER.md or conventional `_backlog`, `backlog` or `plans` segments; adapt that filter explicitly for another layout. Exact board commands should address the project's actual root/backlog/profile. This port invokes the helper's report CLI, not its Claude-shaped `hook` mode. S12 owns the maintained root helper's provider support and byte-identical release copy; before that dependency is installed, board stays OFF. Direct probes of this opt-in use a fake ordinary command, not a claim that the future helper is integrated.

SubagentStop consumes only `last_assistant_message`; all transcript fields are ignored. Its finding heuristic warns when a long findings-like report lacks citations or severity, and skips clean/no-message reports. It neither selects a role nor supplies dispatcher authorization. S05 must carry its report contract in role instructions; hook warning delivery to the orchestrator is still a native gate.

PreCompact warns that the active plan/handoff must already hold state. It does not write files, discover an authoritative plan by mtime, save the chat or promise post-compaction context. SessionStart on source compact can deliver the ordinary branch banner, but this is not durable handoff reinjection. Stop/SubagentStop never return additionalContext, decision:block, continue:false or exit 2 for advisory failures.

## Verification and activation

Run `python3 tools/tests/test_codex_hooks.py` from the release checkout for safe direct fixtures. It copies only hook payload into throwaway installed projects, uses fake formatter/check/notification commands, and treats prohibited requests only as inert JSON data. Syntax and event-specific output assertions are static/direct evidence, not native parser or delivery evidence.

Native activation must separately show project layer selection, `/hooks` review, loaded definitions/dependencies/opt-ins and actual event completion/block evidence through the runtime UI/event stream. Do not edit trust storage, bypass review, trigger unsupported ask or read transcripts to manufacture that evidence. Until those checks run, R02 remains UNVERIFIED even when direct fixtures PASS. Hooks are enabled by the runtime by default, but host/managed feature policy can disable them.
