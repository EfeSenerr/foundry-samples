# 00 - Basic agent

One prompt and one real model response through Foundry, authenticated with Entra.
Start with the [repository setup](../README.md#setup-on-windows), then run from
the **repository root**:

```powershell
uv run python -m 00_basic.main
```

The demo asks for the capital of France and verifies that the response includes
Paris. It uses the shared root `.env` and `demo_support.py`; it does not deploy
an agent or provision Azure resources.

## Upstream sample

[Current Microsoft sample: 01_hello_agent.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/01-get-started/01_hello_agent.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/01-get-started/01_hello_agent.py).
This adaptation adds customer-supplied configuration, explicit Azure CLI
credentials, and a response check. The current link follows upstream `main`;
local dependencies remain pinned rather than automatically tracking upstream.
Microsoft's MIT notice is retained; see [LICENSE](../LICENSE).
