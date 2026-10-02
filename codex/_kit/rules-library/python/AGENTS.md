# Python pack routing

This is a build-time reading index. Install selected rules under the pack's own directory and translate the rows below into the project rules INDEX. Do not copy this file over root AGENTS.md. Read the project profile, applicable AGENTS guidance and INDEX baseline before pack rows; reconsider relevance when scope expands. Frontmatter paths are routing metadata, not an automatic loader.

Use actual project roots and approved conventions. Reconcile the pack assumptions before activating affected rules; preserve existing project scopes and exclusions. Examples and preferred tools do not authorize dependency installation or invent project commands. Run only authorized commands from the project profile; never stage or commit. Do not inspect environment files, credentials or connection settings without explicit task/target authorization.

Briefly describe the intended implementation and why before editing. Keep the simpler approach and avoid speculative infrastructure. Create tests or documentation only when explicitly requested; do not automatically run tests, linters or formatters. Project rule changes need existing task authorization or an explicit decision.

Read language/design rows for Python implementation or substantive review, the test row only for test work or a test verdict, and conditional rows only when selected by evidence. The package/runtime version and toolchain come from the project profile; uv, ruff and strict type checking are preferences to reconcile, not commands to guess.

| When | Rule | Default scope to reconcile | Sections / references |
|---|---|---|---|
| Python implementation/review | [Style](agents/rules/python-style.md) | Python source roots, *.py | Public types, dataclasses, dispatch, names, paths, docstrings |
| Python design/implementation/review | [Design](agents/rules/python-design.md) | Python source roots, *.py | Protocols, functions, packages, inward dependencies, pure core, services, exceptions, logging |
| Python tests or coverage verdict | [Testing](agents/rules/python-testing.md) | Actual test roots, test_*.py, *_test.py, conftest.py | Behavior, fixtures, boundary doubles, async safety; follow authorized test scope |
| Selected: asyncio/concurrency | [Async](agents/rules/python-async-concurrency.md) | Actual async Python modules | Task lifetime, cancellation, commits, CPU pools, retries, shutdown, bounded loops |
| Selected: pandas/numpy | [Data](agents/rules/python-data.md) | Actual data Python modules | Array/frame correctness, time, cache invalidation; SQLite sections only if SQLite is used |
| Selected: logging/service application | [Observability](agents/rules/python-observability.md) | Actual instrumented Python modules | Setup, structured logs, correlation, metrics at edges |
