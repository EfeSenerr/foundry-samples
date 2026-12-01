# 09 - WorkIQ

Connect the agent to Microsoft's standalone WorkIQ MCP server. Complete the
[repository setup](../README.md#setup-on-windows), including `npm ci`, then run
from the **repository root**:

```powershell
uv run python -m 09_workiq.main
```

The default question asks for `WORKIQ_CONNECTION_OK` without searching emails,
files, calendar entries, Teams, or personal details. It verifies an actual
WorkIQ tool call and connection marker, **not enterprise-search relevance**.
Only the read-only `ask` tool is exposed.

## Separate Microsoft 365 authentication

Azure CLI login authenticates Foundry, not WorkIQ. The pinned standalone WorkIQ
CLI has its own cached account, EULA, license, tenant consent, and network
requirements. An editor's connected WorkIQ tool does not prove this CLI is signed in.

If sign-in or EULA acceptance is required, review the terms and complete the
relevant step yourself:

```powershell
node .\node_modules\@microsoft\workiq\bin\workiq.js auth login
# Only after reviewing and accepting the terms yourself:
node .\node_modules\@microsoft\workiq\bin\workiq.js accept-eula
```

The demo never accepts terms or grants consent automatically. Set `WORKIQ_ACCOUNT`
in the root `.env` only to select an already cached account. Licensing or
administrator-consent requirements must be resolved with your tenant administrator;
Azure RBAC assignments are not a substitute.

To explicitly opt into a real read-only workplace question:

```powershell
uv run python -m 09_workiq.main --question "Summarize my meetings for today with source references."
```

**This can display private organizational content. Review the data before using
your work account on a customer-facing screen.** Mutation, sharing, and
EULA-acceptance tools are excluded. Tenant-dependent failures are not hidden.

## Upstream pattern and WorkIQ source

This is a **custom WorkIQ integration**, not a copied WorkIQ sample.

- [Current Microsoft Agent Framework MCP pattern](https://github.com/microsoft/agent-framework/blob/main/python/samples/02-agents/providers/foundry/foundry_chat_client_with_local_mcp.py)
- [Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/providers/foundry/foundry_chat_client_with_local_mcp.py)
- [Current Microsoft WorkIQ source and guidance](https://github.com/microsoft/work-iq-mcp)

The MCP pattern is adapted to the pinned `@microsoft/workiq@1.0.1` package, its
own authentication, a read-only tool allowlist, and a connection-only default
question. Current links follow upstream development; local packages stay pinned.
Agent Framework attribution is in [LICENSE](../LICENSE). WorkIQ is a **separate
dependency under its own terms**, not this repository's MIT license. Its EULA
and notices are installed under `node_modules\@microsoft\workiq`.
