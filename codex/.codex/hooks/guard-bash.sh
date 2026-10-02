#!/usr/bin/env bash
# Installed stdlib handler; no checkout/global helper dependency.
hook_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if output=$(python3 -B "$hook_dir/dispatch.py" guard-bash 2>/dev/null); then
  printf '%s\n' "$output"
else
  printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"Policy handler unavailable; operator review required."}}'
fi
