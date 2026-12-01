# 05 - Human in the loop

Pause a tool call, inspect its arguments, and approve or reject it.
Complete the [repository setup](../README.md#setup-on-windows), then run from
the **repository root**:

```powershell
uv run python -m 05_human_in_the_loop.main
```

Enter `y` to approve the **simulated** berth reservation; any other input rejects
it. The action changes only an in-memory list. No real reservation or Microsoft
365 data changes. Approval remains bound to the issuing `AgentSession`.

For automated rehearsal of **both** decisions:

```powershell
uv run python -m 05_human_in_the_loop.main --smoke
```

The checks require zero executions before approval, exactly one after approval,
and zero after rejection. Approval validation is not disabled.

## Upstream sample

[Current Microsoft sample: function_tool_with_approval_and_sessions.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/02-agents/tools/function_tool_with_approval_and_sessions.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/tools/function_tool_with_approval_and_sessions.py).
This adaptation adds interactive approval, a synthetic reservation, Entra, and
checks for both branches. The current link follows `main`; local dependencies
are pinned. See [LICENSE](../LICENSE) for Microsoft's MIT notice.
