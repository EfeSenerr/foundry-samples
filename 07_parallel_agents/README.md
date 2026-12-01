# 07 - Parallel agents

Run operations, customer-service, and risk specialists concurrently on the same
synthetic scenario. Complete the [repository setup](../README.md#setup-on-windows),
then run from the **repository root**:

```powershell
uv run python -m 07_parallel_agents.main
```

`ConcurrentBuilder` fans the task out to three agents. Each participant must
produce a response, and their outputs are shown separately. No operational
systems are read or changed.

## Upstream sample

[Current Microsoft sample: concurrent_agents.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/03-workflows/orchestrations/concurrent_agents.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/03-workflows/orchestrations/concurrent_agents.py).
Port specialists replace product-launch specialists; Entra configuration and
participant checks are added. The current link follows upstream `main`; local
dependencies remain pinned. See [LICENSE](../LICENSE) for Microsoft's MIT notice.
