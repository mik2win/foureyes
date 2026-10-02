#!/usr/bin/env bash
# Installed stdlib handler; no checkout/global helper dependency.
hook_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if output=$(python3 -B "$hook_dir/dispatch.py" stop-notification 2>/dev/null); then
  printf '%s\n' "$output"
else
  printf '%s\n' '{"systemMessage":"Hook advisory unavailable; check Python and local helpers."}'
fi
