# 12 - Hosted Foundry Toolbox

The hosted agent calls **one Foundry-managed toolbox endpoint**, not the external
MCP server directly. The toolbox exposes the public Microsoft Learn documentation
server. No API keys, WorkIQ connection, private documents, shell execution, or
write tools are included.

Follow the [shared hosted setup](../README.md#hosted-demos-11-12) first.
From the repository root, explicitly create the approved toolbox:

```powershell
azd deploy demo-12-learn-tools -C .\12_hosted_toolbox --no-prompt
azd ai toolbox show demo-12-learn-tools -C .\12_hosted_toolbox --output json
```

Then run locally:

```powershell
$env:TOOLBOX_NAME = "demo-12-learn-tools"
uv run python .\12_hosted_toolbox\src\agent-framework-agent-with-foundry-toolbox-responses\main.py
```

In another terminal:

```powershell
azd ai agent invoke demo-12-hosted-toolbox -C .\12_hosted_toolbox --local "Use Microsoft Learn to explain Foundry hosted-agent managed identity. Cite the documentation."
```

The agent listens on loopback port 8088 by default. Local hosting still makes
real Entra-authenticated requests to your Foundry model and toolbox. Missing
toolbox configuration fails explicitly. `TOOLBOX_ENDPOINT`, when set, overrides
`TOOLBOX_NAME`; do not inadvertently point it to another toolbox.

To deploy and invoke the **actual hosted version**:

```powershell
azd deploy demo-12-hosted-toolbox -C .\12_hosted_toolbox --no-prompt
azd ai agent invoke demo-12-hosted-toolbox -C .\12_hosted_toolbox --new-session "Use Microsoft Learn to explain Foundry hosted-agent managed identity. Cite the documentation."
```

Show the tool call `microsoft_learn___microsoft_docs_search` and its source URL.
`FoundryToolbox` obtains fresh Entra tokens and forwards the platform request
context; the hosting server opens/closes tools within request-owned agent lifetimes.
The public documentation server needs no separate service credentials.
MCP calls have a 120-second request budget; the SDK default of 30 seconds proved
too short on one rehearsal. The sample does not retry or hide failed tool calls.

The toolbox specifies `require_approval: never` because every exposed tool reads
public documentation. This is **not** an approval policy for arbitrary toolboxes.
Review tool scope, consent, and approval before adding other servers. Removing
or changing tool resources should not be confused with changing agent instructions.

Automated **local** rehearsal after creating the toolbox:
`uv run python .\smoke_test_hosted.py --only 12`.
It verifies an actual tool call and a documentation citation, not just model text.
Deployment is billable; remove only these dedicated demo resources when finished.
See [source mapping](../SOURCES.md) and [validation boundaries](../VALIDATION.md).
