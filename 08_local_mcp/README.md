# 08 - Local MCP server

Start a separate local stdio MCP server, discover its tools, and ground the
agent's answer in their results. Complete the
[repository setup](../README.md#setup-on-windows), then run from the
**repository root**:

```powershell
uv run python -m 08_local_mcp.main
```

`main.py` starts the sibling `local_mcp_server.py` automatically using the same
Python interpreter. Its read-only tools return synthetic container
**DEMO1234567**, release code **DEMO-7429**, and gate hours **06:00-22:00 UTC**.
The checks require discovery and execution of both tools and those facts in the
answer. The server exits when the client closes.

The server uses MCP SDK 2's `MCPServer`, not the removed `FastMCP` import.
The optional `tenacity` dependency needed by MCP recovery is explicit in the
root dependency manifest.

## Upstream sample

[Current Microsoft sample: foundry_chat_client_with_local_mcp.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/02-agents/providers/foundry/foundry_chat_client_with_local_mcp.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/providers/foundry/foundry_chat_client_with_local_mcp.py).
The upstream public Microsoft Learn MCP integration becomes a genuinely local
server with synthetic port tools. The server and behavioral checks are added
supporting code, not an unmodified upstream file. The current link follows
`main`; local dependencies remain pinned. See [LICENSE](../LICENSE).
