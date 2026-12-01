# 06 - Sequential agents

A planner proposes a synthetic vessel-arrival plan, then a reviewer identifies
a risk and mitigation. Complete the [repository setup](../README.md#setup-on-windows),
then run from the **repository root**:

```powershell
uv run python -m 06_sequential_agents.main
```

The functional workflow passes the planner's **visible text** to the reviewer,
not provider-specific reasoning state. Both outputs are shown; the reviewer must
retain berth **B7** and **14:30 UTC** from the plan.

The original shared-history `SequentialBuilder` approach repeatedly returned
Foundry HTTP 500 for the reviewer on the reference Luna deployment. The exact
server-side cause was not returned. This demo instead follows the upstream
functional-workflow pattern with explicit text handoff.

## Upstream sample

[Current Microsoft sample: 05b_functional_workflow_with_agents.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/01-get-started/05b_functional_workflow_with_agents.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/01-get-started/05b_functional_workflow_with_agents.py).
Synthetic arrival planning replaces poem writing/review; configuration and
authentication use shared Foundry/Entra helpers. The current link follows `main`,
while local dependencies stay pinned. See [LICENSE](../LICENSE) for the MIT notice.
