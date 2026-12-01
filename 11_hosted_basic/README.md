# 11 - Hosted basics: Responses API

A port-operations assistant using `ResponsesHostServer` with host-managed history.
Runs on loopback locally or as a Microsoft Foundry hosted agent with Entra identity.
The example has no tools and uses only synthetic customer-provided scenarios.

Follow the [shared hosted setup](../README.md#hosted-demos-11-12) first.
From the repository root:

```powershell
uv run python .\11_hosted_basic\src\agent-framework-agent-basic-responses\main.py
```

In a second terminal:

```powershell
azd ai agent invoke demo-11-hosted-basic -C .\11_hosted_basic --local "Remember shipment DEMO-481 is assigned to berth B7."
azd ai agent invoke demo-11-hosted-basic -C .\11_hosted_basic --local "Which berth did I assign to that shipment?"
```

The local server listens on `127.0.0.1:8088`; use `PORT` to choose another port.
It is a development endpoint without HTTP authentication; do not expose it.
Stop it before starting demo 12 on the same port.

To deploy and invoke the **actual hosted version**:

```powershell
azd deploy demo-11-hosted-basic -C .\11_hosted_basic --no-prompt
azd ai agent invoke demo-11-hosted-basic -C .\11_hosted_basic --new-session "Remember shipment DEMO-481 is assigned to berth B7."
azd ai agent invoke demo-11-hosted-basic -C .\11_hosted_basic "Which berth did I assign to that shipment?"
```

Deployment is explicit and billable. azd saves the sandbox/conversation needed
for follow-up turns; `--new-session` starts fresh. This sample does not implement
durable task recovery across crashes. The pinned hosting SDK handles streamed
replacement snapshots without the DevUI compatibility middleware.

Automated **local** rehearsal from the root:
`uv run python .\smoke_test_hosted.py --only 11`.
It checks real model calls, history, isolation, response retrieval, and SSE output.

## Upstream sample

[Current Microsoft sample: responses/basic/main.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/04-hosting/foundry-hosted-agents/responses/basic/main.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/04-hosting/foundry-hosted-agents/responses/basic/main.py).
This adaptation adds request-owned Entra clients, port-operations instructions,
and loopback-only local binding. It explicitly selects Azure CLI locally and
managed identity when hosted, propagates platform headers, and closes SDK clients
per request. See [LICENSE](../LICENSE) for Microsoft's MIT notice.

The azd project was initialized from the official
[current 01-basic deployment scaffold](https://github.com/microsoft-foundry/foundry-samples/blob/main/samples/python/hosted-agents/agent-framework/responses/01-basic/azure.yaml)
([original scaffold revision](https://github.com/microsoft-foundry/foundry-samples/blob/28731fe678455c0cf2b440765e4fb097ab634211/samples/python/hosted-agents/agent-framework/responses/01-basic/azure.yaml)).
It was changed to reuse an existing project/model and a Python 3.13 remote code
build, with no project/model provisioning declarations. The runtime follows the
Agent Framework sample above, not the scaffold's older shared-client approach.
Current upstream links follow `main`; this repository keeps its dependencies pinned.

## Validation scope

The 2026-11-16 Luna/Entra rehearsal passed locally and in Azure: hosted version 2
streamed exactly `HOSTED_LUNA_OK` and completed successfully. Stored-response GET,
random-reference history, isolation, and exact SSE text were checked locally;
that rehearsal did not separately test remote multi-turn history.
No new project, model, ACR, or manual role assignment was needed in that environment.

Private reports/logs stay under ignored `artifacts\` and `.azure\`. These are
historical results, not a service-availability guarantee; rerun before presenting.
The optional evaluation suite was deferred, so no quality-evaluation or production
readiness claim is implied. Local credentials use the subscription's directory
when configured, otherwise the explicit tenant, because Azure CLI token requests
reject specifying both.
