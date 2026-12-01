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

## Upstream sample

[Current Microsoft sample: responses/foundry_toolbox/main.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/04-hosting/foundry-hosted-agents/responses/foundry_toolbox/main.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/04-hosting/foundry-hosted-agents/responses/foundry_toolbox/main.py).
This adaptation retains request-owned Entra clients and platform headers but
uses only public Microsoft Learn tools instead of the upstream mixed-service
toolbox. See [LICENSE](../LICENSE) for Microsoft's MIT notice.

The azd project was initialized from the official
[current 04-foundry-toolbox deployment scaffold](https://github.com/microsoft-foundry/foundry-samples/blob/main/samples/python/hosted-agents/agent-framework/responses/04-foundry-toolbox/azure.yaml)
([original scaffold revision](https://github.com/microsoft-foundry/foundry-samples/blob/28731fe678455c0cf2b440765e4fb097ab634211/samples/python/hosted-agents/agent-framework/responses/04-foundry-toolbox/azure.yaml)).
It reuses an existing project/model, uses a Python 3.13 remote code build, and
removes PAT, OAuth, and language-service connections, web search, and code
interpreter. The runtime follows the Agent Framework sample above rather than
the scaffold's older shared-client implementation. Current links follow `main`;
this repository keeps its dependencies pinned.

## Validation scope

The 2026-11-16 Luna/Entra rehearsal passed locally and in Azure: hosted version 3
used its own agent identity to call `microsoft_learn___microsoft_docs_search`,
returned a successful tool result, and cited Learn documentation. Toolbox version 1
was read back with only the public Learn MCP endpoint. No API key, manual RBAC
assignment, new project, or additional model was required in that environment.

One later local run hit the SDK's default 30-second MCP call timeout. The agent
reported the failed lookup; after setting the separate 120-second request budget,
both local and updated remote checks passed. The rehearsal rejects unsuccessful
or non-JSON tool results even if the outer response says `completed` or model text
includes a citation. It does not automatically retry service failures.

Private evidence stays in ignored `artifacts\readiness-hosted-local.json`,
`readiness-hosted-remote.json`, and server/invocation logs. The public documentation
service remains an external dependency; rerun before presenting. These historical
smoke results do not imply production readiness or a completed evaluation suite.
