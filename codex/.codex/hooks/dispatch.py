"""One event-specific JSON result. Guard errors deny; advisory errors never block."""

import json
import sys

from common import deny, emit, warning


def main():
    name = sys.argv[1] if len(sys.argv) == 2 else ""
    policy = name == "guard-bash"
    try:
        payload = json.loads(sys.stdin.read())
        if not isinstance(payload, dict):
            raise ValueError("event object required")
        if policy:
            from policy import guard
            result = guard(payload)
        else:
            from advisory import handle
            result = handle(name, payload)
    except Exception:
        # Do not log raw inputs, patch contents, paths, commands or exception values.
        result = (deny("Policy could not validate this request; use an operator action after review.")
                  if policy else warning("Hook advisory unavailable; inspect its local input/dependencies."))
    emit(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
