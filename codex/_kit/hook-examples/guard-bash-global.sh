#!/bin/bash
# Shared operation checks; native filesystem permissions remain authoritative.
hook_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if ! /usr/bin/python3 -B "$hook_dir/global_guard.py"; then
  printf '%s\n' 'BLOCKED: global operation guard unavailable' >&2
  exit 2
fi
