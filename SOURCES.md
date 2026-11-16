# Upstream sources and adaptations

The numbered demos retain Microsoft's copyright header and adapt the MIT-licensed
[microsoft/agent-framework](https://github.com/microsoft/agent-framework) samples.
The upstream MIT license is preserved in `LICENSE`.

**Upstream revision:** `e2f52bc5a0c4b5e26901f63102fe509e51b48a92`

Each source link opens the exact upstream file at that revision, rather than a
moving `main` branch. These demos are adaptations, not unmodified copies.

| Local demo | Exact upstream source | Main adaptation |
|---|---|---|
| [00 Basic](00_basic.py) | [01_hello_agent.py][source-00] | Shared local configuration, Entra credentials, and a response check. |
| [01 Streaming](01_streaming.py) | [foundry_chat_client_basic.py][source-01] | Streaming-only presentation and replacement-snapshot compatibility. |
| [02 Function tools](02_function_tools.py) | [02_add_tools.py][source-02] | Synthetic berth lookup instead of weather; verify tool execution. |
| [03 Conversation](03_conversation.py) | [03_multi_turn.py][source-03] | Random shipment reference, follow-up recall, and fresh-session isolation. |
| [04 Structured output](04_structured_output.py) | [client_with_structured_output.py][source-04] | Foundry/Entra instead of OpenAI key authentication; typed arrival extraction. |
| [05 Human in the loop](05_human_in_the_loop.py) | [function_tool_with_approval_and_sessions.py][source-05] | Interactive approval and simulated reservation; test both decisions. |
| [06 Sequential agents](06_sequential_agents.py) | [05b_functional_workflow_with_agents.py][source-06] | Planner-to-reviewer text handoff instead of poem writing and review. |
| [07 Parallel agents](07_parallel_agents.py) | [concurrent_agents.py][source-07] | Three port specialists instead of product-launch specialists. |
| [08 Local MCP](08_local_mcp.py) | [foundry_chat_client_with_local_mcp.py][source-08] | Separate local stdio server with synthetic tools instead of public HTTP MCP. |
| [09 WorkIQ](09_workiq.py) | [Local MCP pattern][source-08] + [Microsoft WorkIQ][source-workiq] | Custom integration, not a copied WorkIQ sample; read-only tool allowlist and connection check. |
| [10 DevUI](10_devui.py) | [in_memory_mode.py][source-10] | Two Foundry agents, synthetic berth tool, loopback authentication, and streaming compatibility. |
| [11 Hosted basics](11_hosted_basic/src/agent-framework-agent-basic-responses/main.py) | [responses/basic/main.py][source-11] | Request-owned Entra clients, port-operations instructions, loopback local binding, and remote Python code deployment. |
| [12 Hosted Foundry Toolbox](12_hosted_toolbox/src/agent-framework-agent-with-foundry-toolbox-responses/main.py) | [responses/foundry_toolbox/main.py][source-12] | Same request-owned lifecycle, but a dedicated public Microsoft Learn toolbox instead of the upstream mixed-service toolbox. |

[source-00]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/01-get-started/01_hello_agent.py
[source-01]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/providers/foundry/foundry_chat_client_basic.py
[source-02]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/01-get-started/02_add_tools.py
[source-03]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/01-get-started/03_multi_turn.py
[source-04]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/providers/openai/client_with_structured_output.py
[source-05]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/tools/function_tool_with_approval_and_sessions.py
[source-06]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/01-get-started/05b_functional_workflow_with_agents.py
[source-07]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/03-workflows/orchestrations/concurrent_agents.py
[source-08]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/providers/foundry/foundry_chat_client_with_local_mcp.py
[source-10]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/02-agents/devui/in_memory_mode.py
[source-11]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/04-hosting/foundry-hosted-agents/responses/basic/main.py
[source-12]: https://github.com/microsoft/agent-framework/blob/e2f52bc5a0c4b5e26901f63102fe509e51b48a92/python/samples/04-hosting/foundry-hosted-agents/responses/foundry_toolbox/main.py
[source-workiq]: https://github.com/microsoft/work-iq-mcp

The shared configuration, streaming adapter, synthetic local MCP server, smoke-test
runner, and regression tests are supporting code added for this demo collection;
they are not presented as verbatim upstream sample files.

### Hosted deployment scaffolds

The azd projects for 11 and 12 were initialized from the official curated
[microsoft-foundry/foundry-samples](https://github.com/microsoft-foundry/foundry-samples)
catalog at revision `28731fe678455c0cf2b440765e4fb097ab634211`:

| Demo | Exact scaffold manifest | Deployment adaptations |
|---|---|---|
| 11 | [01-basic/azure.yaml][scaffold-11] | Existing project/model only; Python 3.13 remote code build; no project or model provisioning declarations. |
| 12 | [04-foundry-toolbox/azure.yaml][scaffold-12] | Same code build plus one documentation-only toolbox; removed PAT, OAuth, language-service connections, web search, and code interpreter. |

[scaffold-11]: https://github.com/microsoft-foundry/foundry-samples/blob/28731fe678455c0cf2b440765e4fb097ab634211/samples/python/hosted-agents/agent-framework/responses/01-basic/azure.yaml
[scaffold-12]: https://github.com/microsoft-foundry/foundry-samples/blob/28731fe678455c0cf2b440765e4fb097ab634211/samples/python/hosted-agents/agent-framework/responses/04-foundry-toolbox/azure.yaml

The runtime implementations follow the Agent Framework source links above, not
the catalog's older shared-client implementation. The demos explicitly select
Azure CLI credentials locally and managed identity when hosted, propagate
platform headers, and clean up per-request SDK clients. Direct deployment
dependencies are pinned in each service's `requirements.txt`; the local Windows
dependency graph remains locked in the root `uv.lock`.

Adaptations:

- Shared local Foundry project configuration and Azure CLI/Entra credentials.
  Supply your own endpoint and deployment name in an untracked `.env` file.
- Synthetic port-operations scenarios instead of the original weather, marketing,
  and city examples; no operational-system or Microsoft 365 writes.
- Observable behavioral checks and a repeatable live smoke-test runner.
- The structured-output sample uses Foundry instead of OpenAI key authentication.
- A separate local stdio MCP server replaces the public Microsoft Learn HTTP
  server, so demo 08 demonstrates a genuinely local server without another service.
- The local server uses MCP SDK 2's `MCPServer`, not the removed `FastMCP` import.
- Human approval is interactive by default, with a separate automated approval
  and rejection rehearsal; session-bound approval validation remains enabled.
- The original `SequentialBuilder` shared-history example repeatedly returned
  Foundry HTTP 500 on this Luna deployment. Demo 06 instead uses the upstream
  functional-workflow pattern and passes the planner's visible text explicitly
  to the reviewer, without passing provider-specific reasoning state between agents.
- WorkIQ exposes only its discovered `ask` tool and uses its own authentication.
- DevUI is loopback-only, authenticated, and does not auto-open a browser or enable
  external telemetry export.
- The SDK streams append deltas followed by `merge_mode="replace"` snapshots.
  The pinned DevUI beta treats both as append deltas, duplicating text and tool
  arguments. Demos 01 and 10 use public agent middleware to translate equivalent
  snapshots into append-only deltas. The adapter preserves metadata and fails
  explicitly if a replacement would revise content already displayed; it does not
  patch installed dependencies or silently discard corrections.

WorkIQ is a separate dependency under its own terms, **not** under this repository's
MIT license. Reference:
[Microsoft Work IQ](https://github.com/microsoft/work-iq-mcp).
The local pinned npm package is `@microsoft/workiq@1.0.1`; its EULA and notices
are included in `node_modules\@microsoft\workiq` after `npm ci`.
