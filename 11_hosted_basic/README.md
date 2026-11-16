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
See [source mapping](../SOURCES.md) and [validation boundaries](../VALIDATION.md).
