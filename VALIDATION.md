# Live validation snapshot

**Date:** 2026-11-16

**Reference environment:** Windows, Python 3.13.13, dependencies from `uv.lock`
and `package-lock.json`.

**Model deployment:** `gpt-6-luna` throughout; no fallback to another model.

**Foundry project:** a privately configured project; supply your own endpoint in `.env`.

**Authentication:** `AzureCliCredential` / Microsoft Entra; no Azure API keys.

The full real-service rehearsal passed **11/11 demos**. After identifying and
correcting the DevUI streaming display issue, demos **01 and 10** passed an
additional targeted live rerun, including an exact streamed-text assertion.
The entire 00-10 suite passed again after installing the hosted-agent dependencies.
Together with the two hosted local checks below, all **13 demos** have successful
real-service rehearsals. **28 focused regression tests** pass.

| Demo | Result | Observed behavior |
|---|---|---|
| 00 Basic | PASS | Real model answer through the configured Foundry project. |
| 01 Streaming | PASS | Visible incremental text; final snapshots no longer duplicate it. |
| 02 Function tools | PASS | Actual Python execution; response includes tool-provided 14:30 availability and 12.5 m draft. |
| 03 Conversation | PASS | Random shipment reference recalled in the same session and absent from a fresh session. |
| 04 Structured output | PASS | Parsed Pydantic object; vessel, count, berth, and priority match the supplied notice. |
| 05 Human approval | PASS | Both branches tested: no action before approval, one simulated execution after approval, zero after rejection. |
| 06 Sequential agents | PASS | Planner text passed to reviewer; review retains the specific berth and arrival time. |
| 07 Parallel agents | PASS | Operations, customer-service, and risk agents each produce a response. |
| 08 Local MCP | PASS | Separate local stdio process, two tools discovered and invoked, container release code and gate hours grounded in results. |
| 09 WorkIQ | PASS | Luna calls the standalone WorkIQ MCP `ask` tool; its actual tool result confirms the connection marker. |
| 10 DevUI | PASS | Real HTTP server, UI HTML, authentication rejection, both agents discovered, tool-backed answer, and exact nonduplicated SSE text. |

Most console demos took approximately **7-17 seconds** in the successful full
run; WorkIQ took approximately **43 seconds**. These are observations, not latency
guarantees. DevUI was also exercised in a real browser, including token login,
agent selection, streamed chat, and visible tool activity.

## Compatibility fixes made during validation

- The original `SequentialBuilder` shared-history pattern repeatedly returned
  Foundry HTTP 500 for the reviewer on Luna. The demo now follows Microsoft's
  functional-workflow sample with explicit visible-text handoff. The exact
  server-side cause was not returned by Foundry; no claim is made about it.
- The MCP integration required the optional `tenacity` dependency, which is now
  explicit and locked. The local MCP server uses the SDK 2 `MCPServer` API.
- The first loopback readiness check timed out. Local HTTP checks now ignore
  external proxy settings and tolerate connection/read timeouts during startup;
  Foundry and WorkIQ network routing remains unchanged.
- The pinned DevUI beta appends final SDK replacement snapshots, duplicating
  response text and displayed tool arguments. A scoped public-middleware adapter
  fixes those append-only consumers without modifying vendor packages.
- DevUI logging is explicitly enabled so its temporary local authentication token
  is actually visible to the presenter.

## Hosted additions: 11-12

Both additions were tested against **the same Luna deployment**, first locally
and then as actual **Azure-hosted agents**, not just imported or packaged.
The deployment used Python 3.13 remote code builds; no Docker, ACR, new Foundry
project, or additional model deployment was provisioned.

| Demo | Local Responses host | Actual Foundry-hosted version |
|---|---|---|
| 11 Hosted basics | PASS: random shipment recall via `previous_response_id`, stored response GET, fresh-request isolation, and exact nonduplicated SSE text. | PASS: version 2 active; deployed Responses endpoint streamed exactly `HOSTED_LUNA_OK` and emitted `response.completed`. |
| 12 Foundry Toolbox | PASS: real managed-toolbox Learn search, successful documentation tool result, and a source citation. | PASS: version 3 active; its own Entra agent identity called `microsoft_learn___microsoft_docs_search` and returned a documentation-grounded answer. |

The dedicated `demo-12-learn-tools` toolbox was created and read back as version 1,
containing only `https://learn.microsoft.com/api/mcp`. The toolbox itself and hosted
agent versions are persistent Azure resources, not mocks. No manual RBAC assignment
or API key was needed in this reference environment. Local code used Azure CLI
identity; the hosted applications selected `ManagedIdentityCredential`.

Local rehearsal takes approximately 20-45 seconds per hosted demo in the reference
run; initial code deployment took approximately two minutes per agent. These are
observations, not performance guarantees. Remote basic streaming and toolbox
execution were verified; the more extensive stored-response/history/isolation
checks ran locally, **not** as a separate remote multi-turn test.

Private evidence is under ignored `artifacts\readiness-hosted-local.json`,
`artifacts\readiness-hosted-remote.json`, and `artifacts\11_hosted.remote.log` /
`12_hosted.remote.log`. The remote SSE logs include actual completed responses
and tool-call output. Never publish those logs or `.azure` environments.
The optional synthetic evaluation suite was explicitly deferred; no evaluation
or production-quality claim is implied by these smoke checks.

One later local run hit the SDK's default **30-second MCP request timeout**.
The agent reported the failed lookup rather than inventing an answer. Demo 12
now sets `request_timeout=120`, separately from the transport timeout. Both
local checks subsequently passed, and the updated hosted version passed
another real tool invocation. The rehearsal rejects error-shaped tool results
even if the outer response says `completed`; it does not automatically retry
or convert service failures into passing results. Public MCP availability is
still an external dependency, so rerun the check before presenting.

The final presenter-configuration check also uncovered Azure CLI's restriction
against specifying both a subscription and tenant on token requests. Local
credentials now use the subscription's directory when a subscription is set,
or the explicit tenant otherwise. This is covered in shared-client and hosted
factory regressions. Real basic and both hosted local checks passed with both
configuration variables present. The final deployed sources (versions 2 and 3)
were each invoked again successfully after this correction.

## Limits of this snapshot

- WorkIQ's default check deliberately did **not** search real email, calendar,
  Teams, or documents. It verifies connectivity and authentication, not the
  relevance or availability of a particular enterprise-data query.
- Demos 00-10 made no real reservations, Microsoft 365 writes, hosted-agent
  deployments, or new Azure resources. The separately approved hosted additions
  created the agents/toolbox listed above. Port data remains synthetic.
- DevUI is a preview dependency. This is a tested local demo setup, not a claim
  of production readiness or a guarantee against future service/tenant changes.
- Rerun `uv run python .\smoke_test.py` before presenting. Full details are in
  gitignored `artifacts\readiness.json` and individual logs; selected reruns are
  in `artifacts\readiness-selected.json`.

The original **14 focused tests** cover failure reporting,
process timeout cleanup, response extraction, streaming snapshot handling, and
customer-supplied configuration. Additional hosted tests cover local-versus-hosted
credential selection, request-owned client cleanup, incomplete responses, and
rejecting unsuccessful toolbox output even when model text contains a citation.
Project identifiers are kept only in untracked
local configuration and generated artifacts, not in this reference snapshot.
