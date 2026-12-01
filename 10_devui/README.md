# 10 - DevUI

Chat with two Foundry agents and inspect tool calls in a browser. Complete the
[repository setup](../README.md#setup-on-windows), then run from the
**repository root**:

```powershell
uv run python -m 10_devui.main
```

Open `http://127.0.0.1:8090` and enter the temporary bearer token printed by DevUI
if prompted. Logging is enabled so the token is visible. This is a local UI
token, **not an Azure API key**; inference still uses Entra. The server binds to
loopback, keeps API authentication enabled, and stops with **Ctrl+C**.

Select **port-demo** and ask:

```text
When is berth B7 available and what is its maximum draft?
```

Select **foundry-chat** for normal conversation. There is no WorkIQ connection,
so these agents cannot expose Microsoft 365 data. The berth data is synthetic.
External telemetry export and automatic browser opening are disabled.

To use another port:

```powershell
uv run python -m 10_devui.main --port 8091
```

The shared streaming middleware prevents the pinned DevUI beta from appending
the SDK's final replacement snapshots twice, for both text and tool arguments.
The live runner checks HTML, authentication rejection, both agents, actual tool
execution, and exact SSE text, and stops its own temporary server afterward.
This preview dependency is not a production-readiness guarantee.

## Upstream sample

[Current Microsoft sample: in_memory_mode.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/02-agents/devui/in_memory_mode.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/devui/in_memory_mode.py).
This adaptation adds two Foundry/Entra agents, synthetic berth tools, authenticated
loopback hosting, and streaming compatibility. The current link follows `main`;
local dependencies remain pinned. See [LICENSE](../LICENSE) for the MIT notice.
