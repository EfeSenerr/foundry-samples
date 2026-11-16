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

## Limits of this snapshot

- WorkIQ's default check deliberately did **not** search real email, calendar,
  Teams, or documents. It verifies connectivity and authentication, not the
  relevance or availability of a particular enterprise-data query.
- No real reservations, Microsoft 365 writes, hosted-agent deployments, or new
  Azure resources were made. Port data and tool actions are synthetic.
- DevUI is a preview dependency. This is a tested local demo setup, not a claim
  of production readiness or a guarantee against future service/tenant changes.
- Rerun `uv run python .\smoke_test.py` before presenting. Full details are in
  gitignored `artifacts\readiness.json` and individual logs; selected reruns are
  in `artifacts\readiness-selected.json`.

Local regression checks also pass: **14 focused tests**, covering failure reporting,
process timeout cleanup, response extraction, streaming snapshot handling, and
customer-supplied configuration. Project identifiers are kept only in untracked
local configuration and generated artifacts, not in this reference snapshot.
