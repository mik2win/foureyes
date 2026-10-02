---
name: audit-security
description: "Read-only security audit combining scoped vulnerability and attack-path evidence, project security rules, security-reviewer results and a separate $deps recommendation into a risk-tiered report. TRIGGER for an audit before deploy, after an external integration or new input surface, or a periodic source audit. DO NOT TRIGGER for dependency/CVE work alone ($deps); a narrow diff security review can use the security-reviewer role with this rubric. No built-in security-review capability is assumed."
---

# Security Audit: the supplied input

## Invocation, scope and runtime

Use the text/path supplied with this skill, the current task or the bounded caller brief as **the supplied input**. Read supplied artifacts explicitly; example placeholders are values, never runtime substitution or raw shell interpolation. Ask missing material questions in Russian using an available user-input tool, otherwise in chat. Existing authorization covers the stated work; only unresolved scope, business intent and irreversible choices need a new decision.

Read `.agents/PROJECT.md`, detect missing/TEMPLATE facts, and use applicable `AGENTS.md` as the explicit fallback. Read `.agents/rules/INDEX.md` and its baseline/relevant rows before edits or verdicts; `paths:` is routing metadata, not an automatic loader. Commands and project paths below come from that profile/fallback. Missing required commands or tools stop the dependent action: name the key/tool, recommend configuring it through `$bootstrap` when available, and continue independent work. `n/a` means unavailable, never a guessed runner. Execute only reviewed Commands strings with safely encoded typed arguments; an Architecture wiring probe must be resolved to a reviewed Commands entry first. Permission denial remains authoritative: report it and the operator route; never switch tools, loosen policy or use raw shell to bypass it.

Use only the live host's read/search/edit/shell/web/question capabilities. Discover deferred tools through its actual discovery interface when needed, without guessing schemas. Cross-skill calls use `$name` when supported, otherwise explicit reads of installed `.agents/skills/<name>/SKILL.md` and required companions. Missing required references block that stage with the exact path; a recommendation does not execute a later stage. Do not substitute another provider's copy.

Before authorized delegation, read `.agents/docs/agent-dispatch.md` and `.agents/rules/_generic/delegation.md`. Check actual role selector/discovery and final-result collection. With no selector, inject the full decoded role instructions and bounded brief; disclose host fallback and native selection UNVERIFIED. A task label loads no role. Inherit active model/effort; no automatic fork or filesystem isolation is assumed. Collect, validate and spot-check every required final report before a verdict; a notification, timeout or finished flag is not a report. Optional analysis may run inline with loss of fresh context stated; self-review cannot close an independent audit/verification gate. Missing independent results keep that gate UNVERIFIED and the plan PARTIAL. Parent owns plan/report writes and decisions; read-only roles return evidence only, including when reading this skill as a rubric, and do not launch its orchestration.

Honor the supplied scope and consumer policy before writes or runs, including explicit restrictions on test changes. Write only authorized owned files and artifacts; unrelated defects are findings to hand off, never permission to expand scope. A parallel wave uses targeted verification and proposed coordinator updates. Never stage, commit, push, deploy or publish; offer commands as text only. Commit/PR text stays English with no tool authorship. Never access `.env*`, credentials, private keys/PEM, secret directories or native auth/memory/transcript stores without explicit target-specific authorization. Search only permitted source paths with secret paths excluded and avoid printing values; report suspected leaks by location/name only.

When a plan/card/spec was handed in, load its linked decisions, ledger and latest log before continuing. The artifact carries scope, US/AC traceability, progress, deviations and pending verification across sessions. Resume at the first unfinished step after checking current code against recorded evidence; do not repeat unchanged completed checks or require previous chat. If input changed, rerun the affected check and record why. Keep the on-disk ledger and append the result before the final reply using the referenced work-log contract.


the supplied input scopes the audit: a file, a directory, or empty/`full` = the whole source tree per `PROJECT.md` → Architecture.

This skill is the **orchestrator**, not another scanner. It sequences the pieces the kit already ships and folds their output into one risk-tiered verdict:

- `rules/_generic/code.md` — the baseline every finding traces back to.
- Scoped vulnerability rubric in Phases 1–4 — trace input, privilege, sink and impact; no built-in security-review is assumed.
- **`security-reviewer`** agent — the read-only deep analysis, run per scope.
- **`$deps`** — the CVE/dependency audit (delegate; never duplicate here).

This skill **proposes** — it never edits code, rotates keys, or upgrades packages. It reports; the user decides and acts.

---

## Phase 0 — Load profile

1. Read `.agents/PROJECT.md` → **Stack** (language, framework), **Architecture** (trust boundaries, entry points, where untrusted input enters), and **Commands**. The source globs, entry points, and secret-loading convention all come from here — never guess them.
2. Read `rules/_generic/code.md` (the baseline) and `rules/_generic/observability.md` (shared secret-redaction stance). After Phase 1, read any `paths`-matched **stack security rule** (e.g. a `*-security.md` pack) for framework specifics.
3. **No profile yet?** If `PROJECT.md` is missing or still `TEMPLATE` (pre-`$bootstrap`), do not stop: prefer the root `AGENTS.md` (read explicitly when needed) when it carries the stack, source layout, and trust boundaries; otherwise infer them from the tree (manifests, lockfiles, entry points, env handling). State your assumptions at the top of the report, and proceed against the generic security rule plus the scoped vulnerability rubric below. Note that stack-specific security checks are unavailable until `$bootstrap` runs.

The grep sweeps below are **language-neutral triage** — fast pointers to code worth a human (or the agent's) closer look. Adapt the patterns to the stack's syntax from `PROJECT.md`; substitute the real source glob for `<src>`. A grep hit is a lead, not a finding.

---

## Phase 1 — Secrets

Inspect permitted source/config/example files for hardcoded credential-shaped literals, excluding `.env*`, secret directories, credentials, private keys and PEM files. Use a location-only search first (`rg --files-with-matches` over explicit permitted paths with exclusions), not a raw matching-line dump. Check safe metadata such as ignored path names without opening protected files or secret-bearing history. Broad audit authorization does not authorize secret-file access; mark those checks NOT COVERED and ask for a specific target only if required.

Verify the source's loading convention uses an environment/secret-store reference; distinguish inert placeholders from suspected credentials without displaying values. Report location and variable name only, never even partial values. A suspected literal is a lead until reachability and impact are established safely. A confirmed exposed live credential is CRITICAL; recommend operator rotation and history remediation, never perform them here. Inability to inspect protected material is a coverage bound, not a clean secret/history verdict.

---

## Phase 2 — Injection (command / SQL / path)

Untrusted input concatenated into a dangerous sink. See `reference/safe-patterns.md` for the fix shape of each.

- **Command** — process/shell APIs invoked on a string built from input, or with a shell enabled. Safe shape: pass an argument vector, keep the shell off. `#command-injection`
- **SQL / query** — a query string interpolating input instead of using bound parameters. Safe shape: the driver's parameter binding, never string formatting. `#sql`
- **Path traversal** — a filesystem path opened from input without confining it to a base directory. Safe shape: resolve to a real absolute path, confirm it stays under the base, reject `..` and absolute escapes. `#path-traversal`
- **Template / eval** — input reaching an `eval`/exec/render-string sink.
- **Output encoding** — input reaching a rendered document. Either the output site escapes by default, or safety is a property the value itself carries — and the second is invisible in the template, so audit where values are *marked* safe, not the templates. `#xss`

Use a location-only `rg` search over explicitly permitted source paths, with secret-path exclusions, for the sink families named above. Do not dump matching lines or secret-bearing log arguments. Open only safe bounded source context to trace each lead; a protected-file lead stays NOT COVERED without specific authorization.

For each hit, trace whether the argument can carry untrusted input (Phase 0 boundaries). No reachable untrusted path ⇒ it is a hardening note at most, or dropped.

---

## Phase 3 — Authorization & trust boundaries

Per `rules/_generic/code.md` → Authorization. Not a grep game — read the entry points `PROJECT.md` → Architecture names and check:

- Every protected action verifies **authentication** (who) **and authorization** (may they, on *this* object) at the layer that owns the resource — not only in the UI/controller.
- Queries and mutations are **scoped to the caller's tenant/owner**; an id from the request is never trusted to already be in scope (IDOR).
- **Deny by default** — no rule matched ⇒ denied; the security decision **fails closed** on error, never silently allows.
- Outbound requests built from input allowlist host/scheme/port and forbid redirects to internal/metadata addresses (SSRF).

---

## Phase 4 — Unsafe deserialization & dangerous defaults

- Deserializing untrusted input with a format that can construct arbitrary objects or run code on load (native object serializers, unsafe YAML/XML loaders, arbitrary pickle/marshal). Safe shape: a data-only/safe loader, and never deserialize untrusted input with a code-capable format. `reference/safe-patterns.md#deserialization`
- Secrets or tokens reaching logs — cross-check `rules/_generic/observability.md`.
- Insecure defaults: debug/admin surfaces on in prod, TLS/cert verification disabled, verbose errors leaking internals, an over-broad CORS or permission default.

Use a location-only `rg` search over explicitly permitted source paths, with secret-path exclusions, for the sink families named above. Do not dump matching lines or secret-bearing log arguments. Open only safe bounded source context to trace each lead; a protected-file lead stays NOT COVERED without specific authorization.

---

## Phase 5 — Dependency trust (delegate)

Do **not** re-audit packages here — CVE scanning and the safe upgrade path are `$deps`' job.

- Point the caller to run **`$deps`** for the full advisory audit (per-severity, direct vs transitive, expand→test→contract upgrade plan).
- In this report, note only what dependency *trust* posture you can see without a scanner: a committed lockfile present? security-sensitive deps pinned vs floating? obviously abandoned/unusual packages? Fold the rest in by reference to `$deps`.

---

## Phase 6 — Deep analysis (delegate)

For non-trivial/subtree scope, dispatch authorized `security-reviewer` analysis through `.agents/docs/agent-dispatch.md`. The role explicitly reads this SKILL.md and `reference/safe-patterns.md` as a vulnerability rubric, not as orchestration: permitted entry points → attacker-controlled input and required privilege → validation/authz boundary → reachable sink → concrete impact and mitigation. Trace a happy and unhappy path, object/tenant ownership, replay/race and compensating controls. An unreachable sink is a hardening lead, not a vulnerability. Read-only analysis must not execute exploit payloads, touch secrets, call remote services or write artifacts.

Supply the installed `.agents/schemas/finding.schema.json` batch contract (`scope` plus `findings`). Agree a mapping before dispatch: CRITICAL/HIGH → critical, MEDIUM → warning, LOW → suggestion, preserving original security severity in `security_severity`; add required effort and attack evidence. Validate results explicitly if the host cannot enforce structured output. Collect each final result, deduplicate against triage and retain refutations. No deploy verdict while a required result is outstanding; absent results mean unscanned scope and UNVERIFIED, never SECURE.

For a thorough whole-tree pass, continue the same reviewer on uncovered entry points/categories; stop when two consecutive bounded rounds add no new findings, deduplicating all seen leads including refutations. Each round must name its remaining coverage; no finite coverage or repeated unchanged gaps → stop with the gaps explicit. A deliberately bounded single pass reports its denominator. Runtime model/effort remains inherited; thorough vs bounded is review depth, not a model setting.

## Phase 6.5 — Verify CRITICALs + completeness (before the verdict)

A CRITICAL here blocks a deploy — it must survive adversarial verification, and the report must survive a completeness attack:

1. **Panel-verify every CRITICAL** (and HIGHs in a thorough pass): spawn the **`finding-verifier`** in **panel mode** — 3 instances in parallel with *perspective-diverse* lenses suited to security claims: `correctness` (is the sink really reachable in current code), `does-it-reproduce` (can the attack path actually be traversed — trace input → sink), `prior-decisions` (isn't this a documented, compensated, or accepted risk). The parent decides by majority only after collecting all three final votes; a missing vote leaves verification UNVERIFIED; a finding that fails the panel is downgraded to a hardening note with a one-line reason, never silently dropped. In a bounded pass, a single verifier per CRITICAL (still mandatory — an unverified CRITICAL cannot support a completed verdict; preserve it as UNVERIFIED and block SECURE).
2. **Completeness critic**: launch the **`completeness-critic`** agent on the draft report + the scope. Its gap list (entry point never scanned, checklist row silently skipped, category with zero findings and no scan evidence) becomes either another audit round or an explicit "not covered: …" section in the report — an audit that silently under-covers is worse than one that admits its bounds.

An optional deterministic read-only panel requires a separately requested workflow and a documented callable host API. Do not emit or launch a presumed Workflow runtime; absent support is UNSUPPORTED. The parent issues the risk verdict only after collected verification/completeness results.

## Output

Every reported issue carries `path:line` (from a file actually opened), a severity, and a concrete attack scenario — who reaches the code with what input/privilege, and what they get. A lead with no reachable attack path is a hardening note or is dropped.

```
## Security Audit — <target>

### Summary
- Risk level: CRITICAL / HIGH / MEDIUM / LOW
- Blocking issues: N   Total findings: N

### CRITICAL (block deploy)
- `path:line` — <issue>. Attack: <who + input → impact>. Fix: <concrete>. (source: rule | scoped rubric | collected role result)

### HIGH (fix before production)
- ...

### MEDIUM (fix soon)
- ...

### LOW / hardening
- ...

### Checklist
- [ ] Secrets: permitted source inspected; protected files/history NOT COVERED unless specifically authorized
- [ ] Injection: no shell-string sinks, parameterized queries, confined paths
- [ ] Authorization: authn + authz at the owning layer, tenant-scoped, fail-closed
- [ ] Deserialization: no code-capable format on untrusted input
- [ ] Logging: no secrets/tokens in logs
- [ ] Dependencies: `$deps` result collected or explicitly NOT COVERED, lockfile committed, sensitive deps pinned
- [ ] Verification: every CRITICAL independently verified (3-lens majority in thorough passes, single verifier in bounded passes); completeness-critic
      gaps resolved or listed under "not covered"

### Not covered
- <scope the audit did NOT reach, from the completeness critic — or "none">

### Verdict: SECURE / NEEDS FIXES / DO NOT DEPLOY / UNVERIFIED
```

End with one line: `X critical, Y high, Z medium — verdict: <…>`.

## Hard rules

- **Propose, never apply.** No edits, no key rotation, no upgrades — report so the user acts.
- **Never print a secret value** — location + variable name only, no partial value. A committed secret is compromised: rotate then scrub.
- **Deep analysis uses this scoped vulnerability rubric;** `$deps` advisory scanning remains separate. Do not claim a built-in security-review or start `$deps` without authorization.
- **Every finding traces** to `rules/_generic/code.md` (or a matched stack rule) or a real, reachable exploit — never a hunch.

## See also

- `security-reviewer` agent with this scoped vulnerability rubric — the deep vulnerability pass this skill drives.
- `$deps` — dependency & CVE audit.
- `rules/_generic/code.md` — the baseline every finding traces to.
