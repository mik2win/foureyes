"""Apply the shared path policy to native patches without reading target contents."""

import sys

try:
    from global_guard import main
except ImportError:
    sys.stderr.write("BLOCKED: global patch guard unavailable\n")
    raise SystemExit(2)


if __name__ == "__main__":
    raise SystemExit(main("apply_patch"))
