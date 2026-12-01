# 03 - Conversation

Show how an explicit agent session retains information across turns.
Complete the [repository setup](../README.md#setup-on-windows), then run from
the **repository root**:

```powershell
uv run python -m 03_conversation.main
```

A random synthetic shipment reference is supplied in turn one and recalled in
turn two. A fresh session must not know that reference. The checks exercise both
recall and session isolation; they do not depend on a fixed reference the model
could memorize from instructions.

## Upstream sample

[Current Microsoft sample: 03_multi_turn.py](https://github.com/microsoft/agent-framework/blob/main/python/samples/01-get-started/03_multi_turn.py)

[Revision originally adapted](https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/01-get-started/03_multi_turn.py).
This adaptation adds a random reference, fresh-session checks, and shared
Foundry/Entra configuration. The current link follows upstream `main`; local
dependencies stay pinned. See [LICENSE](../LICENSE) for Microsoft's MIT notice.
