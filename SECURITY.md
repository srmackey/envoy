# Security

## Reporting

Report a vulnerability privately with a GitHub Security Advisory on this repository. Do not open a public issue for a bug that would write outside the bulletin root and the vault, or expose another chair's mail.

## Trust boundary

- Transport for the MCP server is stdio. The host starts a local process as the user who launched it.
- `envoy view` listens on `127.0.0.1` only. It reads the bulletin and the vault. It does not write them.
- Bulletin files live at `ENVOY_ROOT`. Map tools read and write `MAP.md` there. The server reads a node's identity file when a tool asks for it. The page also reads each chair's inbox, desk, and own status file if it keeps one.
- Statuses, mail notes, and agenda rows are JSON under `ENVOY_HOME`, or `~/.envoy` when that is unset and the bulletin root has no `nexus.md`. When `nexus.md` is present, each nexus folder holds them in `_envoy/`.
- It does not write inbox letters.
- It does not use the network and it does not take a credential.
