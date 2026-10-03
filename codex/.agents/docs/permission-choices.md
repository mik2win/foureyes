# Permission choices during setup

Load this reference when bootstrap, migration or update is selecting or retaining project permissions. Skip it during ordinary coding and journal-only resume/rollback; loading a skill or starting a chat does not authorize changing permissions.

## Text conversation

Before a final setup preview/apply, describe the current project policy and propose settings suited to the task. For a fresh install propose workspace writes, protected policy paths, existing private-path denials and command networking OFF. For update/repeated migration propose retaining the actual current config, including local restrictions, rather than resetting it to defaults. Distinguish recorded manifest choices from observed config; drift needs reconciliation.

Ask in Russian as an ordinary chat message and receive the answer as free text. Do not use a multiple-choice form or require JSON, a numbered option or a particular answer format. A useful starting question is:

> Какие ограничения нужны этому проекту? Предлагаю [краткое описание текущей policy или defaults]: workspace — [чтение/запись], дополнительные правила каталогов — [текущие], сеть — [выключена/разрешённые домены], сетевые операции — [чтение/изменения]. Напишите «оставить как есть» или опишите изменения своими словами: какие каталоги проекта читать, изменять или закрыть; какие домены разрешить или запретить; нужны ли изменения через API. Можно дописать любые дополнительные ограничения. Не присылайте токены, credentials или содержимое secret files.

Wait for the answer before permission mutation; pending/no answer is not acceptance of the proposal. Read-only inventory can continue while waiting. Reuse a clear answer already given for this project and operation in the current conversation; do not ask it again. On update the proposal may be one short summary of current settings with an invitation to change them. “Keep current” means omit the permissions option and retain actual local policy; if no existing policy exists, explicit acceptance of the proposed defaults becomes a normalized choice.

Interpret the answer; for a replacement on update/migration carry forward unspecified current controls rather than filling them from fresh-install defaults. Show a concise text summary: path reads/writes/denials, command network mode, allowed/denied domains, intended remote reads/mutations and additional guidance. Ask only for substantive ambiguity, conflicting instructions or unsupported enforcement. An explicit answer authorizes the described choice within the setup task; do not add a second confirmation just because it was free text. Include the resulting concrete settings in the ordinary plan review before applying.

## Enforcement boundaries

Filesystem and command network controls are separate. Domain allow/deny rules need `features.network_proxy=true`; the renderer enables it whenever network is on. `off` blocks command networking, `allowlist` admits named hosts, and explicit `unrestricted` adds the global allow wildcard. Local/private services need their own explicit host/binding decision. Network selection never grants outside-sandbox commands, bypasses trust or overrides managed host limits.

Remote `read`/`write` is operation intent stored as AGENTS guidance, not HTTP-method or service-side enforcement. Explain this when asking for remote reads: domain filtering does not prevent POST/PUT/DELETE or service mutations; actual read-only access requires appropriate service-side permissions or an enforcing gateway. Do not ask for or provision credentials. Git publication, deploy and other operator actions remain governed by the existing instructions even when network mutations are intended. Hosted search, MCP, connectors and browsers have separate controls.

The helper supports literal project-relative path overrides; absolute/external roots, path globs and arbitrary execution rules need separately scoped reconciliation. Protected instruction/runtime paths and private-path grants cannot be relaxed through this choice. Additional `notes` become project guidance; do not claim native enforcement for prose. Identify requests the installer cannot enforce and resolve them explicitly before apply. A policy choice does not enable optional hooks/automation or authorize reading actual secrets.

## Reviewed helper input

The skill converts the accepted text into the optional `permissions` object below. Users answer in chat; JSON is the helper interface only. Omitted fields normalize to workspace write, no additional paths, network OFF and no notes.

```json
{
  "permissions": {
    "workspace": "read",
    "filesystem": {"src": "read", "build": "write", "private-data": "deny"},
    "network": {
      "mode": "allowlist",
      "domains": {"api.example.com": "allow", "tracking.example.com": "deny"},
      "access": "read",
      "allow_local_binding": false
    },
    "notes": "Do not run project tests or remote mutations without a separate request."
  }
}
```

`workspace` is read/write; path values are read/write/deny. Network mode is off/allowlist/unrestricted; domain keys are lowercase hosts or `*.host`/`**.host`, without scheme, port, path or credentials. `*` requires unrestricted mode. An allowlist needs an allowed host. An off choice has no domains, local binding or write intent. `access` is read/write. The readonly profile narrows every additional project write grant. Root/Git bindings, private-path denials and protected policy remain part of rendering.

Bootstrap/update pass the object with the existing outside-project `--options` file. The manifest retains normalized choices; update without a replacement reuses them while preserving local config through BASE merging. Migration preview accepts the same object through `--options`; apply uses choices bound into the reviewed plan, not a new options file. Existing policy without an explicit replacement stays preserved. A replacement for an owned managed config is a manual proposal; an unmanaged or overlapping policy needs an addressed merge. The proposal is included in the action's policy metadata. Conflicting namespaces, local edits and host restrictions are reconciliation work, never an excuse to broaden access silently.

After apply report selected policy separately from activation. In a fresh native session verify effective project config, proxy/domain behavior and path restrictions before relying on them. Exact hook trust review remains separate; no config choice self-trusts hooks or imports home settings.
