# 01 - Streaming

Watch a Foundry response arrive incrementally rather than waiting for its final text.
Complete the [repository setup](../README.md#setup-on-windows), then run from
the **repository root**:

```powershell
uv run python -m 01_streaming.main
```

The demo checks for visible incremental output. The shared `AppendOnlyStreaming`
middleware converts the SDK's final replacement snapshots into suffix deltas so
text is not printed twice. It preserves metadata and fails explicitly if a
replacement would revise already-displayed text.

## Upstream sample

[Current Microsoft sample: foundry_chat_client_basic.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/02-agents/providers/foundry/foundry_chat_client_basic.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/providers/foundry/foundry_chat_client_basic.py).
This adaptation focuses on streaming, shared Entra configuration, and the snapshot
compatibility fix. The current link tracks upstream `main`, not the locally pinned
package versions. See [LICENSE](../LICENSE) for Microsoft's MIT notice.
