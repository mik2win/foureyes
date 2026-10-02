# React + TypeScript pack routing

This is a build-time reading index. Install selected rules under the pack's own directory and translate the rows below into the project rules INDEX. Do not copy this file over root AGENTS.md. Read the project profile, applicable AGENTS guidance and INDEX baseline before pack rows; reconsider relevance when scope expands. Frontmatter paths are routing metadata, not an automatic loader.

Use actual project roots and approved conventions. Reconcile the pack assumptions before activating affected rules; preserve existing project scopes and exclusions. Examples and preferred tools do not authorize dependency installation or invent project commands. Run only authorized commands from the project profile; never stage or commit. Do not inspect environment files, credentials or connection settings without explicit task/target authorization.

Briefly describe the intended implementation and why before editing. Keep the simpler approach and avoid speculative infrastructure. Create tests or documentation only when explicitly requested; do not automatically run tests, linters or the dev server. Project rule changes need existing task authorization or an explicit decision.

Reconcile Feature-Sliced Design and shared-state assumptions against the actual frontend. Use its existing layers, aliases and hook names when a proposed convention is relaxed; the presence of this pack does not create shared libraries or custom hooks. Read framework-specific API examples only for the installed version.

| When | Rule | Default scope to reconcile | Sections / references |
|---|---|---|---|
| React/TS implementation/review | [Conventions](agents/rules/react-conventions.md) | Actual TS/TSX frontend roots | Types, unconditional hooks, injected context, state, forms, imports |
| Frontend boundaries/imports | [FSD](agents/rules/fsd.md) | Actual frontend roots; source defaults src and app/frontend | Approved layers, downward imports, slice APIs, naming |
| Frontend tests or coverage verdict | [Testing](agents/rules/react-testing.md) | Actual test/spec/e2e roots | Unit behavior and doubles; E2E fixture isolation, selectors, web-first assertions |
| UI markup/style or accessibility review | [Visual hierarchy](agents/rules/ui-visual-hierarchy.md) | Actual TSX/CSS roots | Tokens, grouping, columns, semantics, focus and contrast |
| Selected: Inertia page work | [Inertia](agents/rules/inertia-react.md) | Actual Inertia page roots | Page metadata/envelope, errors, permissions, partial/deferred reloads, forms and URL tabs |
