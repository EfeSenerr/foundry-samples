# 02 - Function tools

Let the agent call a Python function to look up synthetic berth availability.
Complete the [repository setup](../README.md#setup-on-windows), then run from
the **repository root**:

```powershell
uv run python -m 02_function_tools.main
```

The answer must include the tool-provided **14:30 UTC** availability and **12.5 m**
maximum draft for berth B7. The checks verify actual tool execution, not just
plausible model text. No real operational system is contacted.

## Upstream sample

[Current Microsoft sample: 02_add_tools.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/01-get-started/02_add_tools.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/01-get-started/02_add_tools.py).
The upstream weather example becomes a synthetic berth lookup with Entra
authentication and behavioral assertions. The current link follows `main`; this
repo pins its dependencies. See [LICENSE](../LICENSE) for Microsoft's MIT notice.
