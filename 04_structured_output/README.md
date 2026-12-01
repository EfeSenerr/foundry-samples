# 04 - Structured output

Turn a synthetic arrival notice into a typed Pydantic object instead of free text.
Complete the [repository setup](../README.md#setup-on-windows), then run from
the **repository root**:

```powershell
uv run python -m 04_structured_output.main
```

The demo validates the vessel, container count, berth, and priority against the
input notice and prints the structured result. Use a model deployment supporting
structured output.

## Upstream sample

[Current Microsoft sample: client_with_structured_output.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/02-agents/providers/openai/client_with_structured_output.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/providers/openai/client_with_structured_output.py).
This adaptation uses Foundry with Entra instead of OpenAI key authentication and
extracts synthetic port-arrival data. The current link follows upstream `main`,
while local dependencies remain pinned. See [LICENSE](../LICENSE) for the MIT notice.
