# Foundry customer demos: 00-12

Thirteen Python demos adapted from Microsoft's
[Agent Framework samples](https://github.com/microsoft/agent-framework/tree/main/python/samples).
Run the demos against **your own Microsoft Foundry project and model deployment**
with **Microsoft Entra authentication through Azure CLI**. No API keys.

Demos **00-10** run locally and do not provision infrastructure or remote agents.
Demos **11-12** add deployable **Foundry hosted agents** using the Responses API;
demo 12 also creates a documentation-only Foundry Toolbox when explicitly deployed.
Model inference consumes your deployment quota; hosted runtimes incur Azure charges.

## Setup on Windows

Prerequisites: Python 3.13 (or let `uv` manage it), [uv](https://docs.astral.sh/uv/),
Azure CLI, and Node.js 20+ for WorkIQ. The checked-in environment and commands
target Windows; other platforms have not been validated.

You need an existing Microsoft Foundry project, a deployed model supporting the
Responses API, function calling, and structured output, and permission to invoke
that deployment with your Entra identity. Deployment availability varies by region
and subscription. The reference rehearsal used `gpt-6-luna`; set the deployment
name actually available in your project.

```powershell
az login
uv sync --locked
npm ci --ignore-scripts --no-audit --no-fund
Copy-Item .env.example .env
```

If `.env` already exists, edit it instead of overwriting it. Set these required
values before running a demo:

```dotenv
FOUNDRY_PROJECT_ENDPOINT=https://your-foundry-resource.services.ai.azure.com/api/projects/your-project
FOUNDRY_MODEL=your-model-deployment
```

Find the project endpoint in your Foundry project's overview, and use your
**deployment name**, not the model catalog ID. Missing values and unchanged
placeholders cause an explicit configuration error; no personal project is built in.
Python and npm lockfiles make installs reproducible.
`uv.toml` uses Microsoft's package proxy at
`https://packagefeedproxy.microsoft.io/pypi/simple/`; the Python lockfile uses that
feed rather than `files.pythonhosted.org`. Certificate verification remains enabled.
The npm lockfile also pins its package download URL. These package-feed URLs are
dependency sources, not Foundry project endpoints, and contain no credentials.
WorkIQ is pinned locally; demos never download `@latest` during a presentation.

Optionally set `AZURE_SUBSCRIPTION_ID` to select a subscription without changing
your global Azure CLI default. To sign into a different directory, use
`az login --tenant <tenant-id>` and set `AZURE_TENANT_ID` in `.env`.
When a subscription is configured, its directory determines the token tenant;
the code does not also pass `--tenant`, which Azure CLI rejects for token requests.
Local code uses `AzureCliCredential`, not a credential chain that might pick an API key.
Hosted code uses its platform-provided Entra agent identity through `ManagedIdentityCredential`.

## Demo menu

Run commands from this folder. All port, vessel, and container records are
**synthetic**, clearly labeled as such. They are not live operational data.

| # | Demo | Run | What to show |
|---|---|---|---|
| 00 | Basic agent | `uv run python .\00_basic.py` | One prompt and a real model response using Entra. |
| 01 | Streaming | `uv run python .\01_streaming.py` | Visible text arrives incrementally. |
| 02 | Function tools | `uv run python .\02_function_tools.py` | A Python tool supplies berth availability and draft. |
| 03 | Conversation | `uv run python .\03_conversation.py` | A random shipment reference survives a follow-up but not a fresh session. |
| 04 | Structured output | `uv run python .\04_structured_output.py` | A notice becomes a typed, validated JSON object. |
| 05 | Human in the loop | `uv run python .\05_human_in_the_loop.py` | Pause, inspect tool arguments, approve or reject a simulated reservation. |
| 06 | Sequential agents | `uv run python .\06_sequential_agents.py` | A functional workflow passes a planner's text to a reviewer. |
| 07 | Parallel agents | `uv run python .\07_parallel_agents.py` | Operations, customer service, and risk specialists assess the same scenario. |
| 08 | Local MCP server | `uv run python .\08_local_mcp.py` | Start a separate stdio server, discover two tools, and ground the response in their results. |
| 09 | WorkIQ | `uv run python .\09_workiq.py` | The agent calls the standalone WorkIQ MCP server; the default check requests no workplace data. |
| 10 | DevUI | `uv run python .\10_devui.py` | Chat and inspect tool calls in a browser at `http://127.0.0.1:8090`. |
| 11 | [Hosted basics](11_hosted_basic/README.md) | [Hosted setup below](#hosted-demos-11-12) | The same agent behind a Responses endpoint: streaming, stored responses, and conversation history. |
| 12 | [Hosted Foundry Toolbox](12_hosted_toolbox/README.md) | [Hosted setup below](#hosted-demos-11-12) | A hosted agent calls centrally managed Microsoft Learn tools and cites documentation. |

For a short customer walkthrough: **00 -> 02 -> 05 -> 06 -> 08 -> 10**.

**Original samples:** [SOURCES.md](SOURCES.md) maps every demo to its exact
upstream source with clickable revision-pinned links and a summary of the changes.
Demo 09 is a custom WorkIQ integration based on the upstream local-MCP pattern,
not a copied WorkIQ example.

### Human approval

Demo 05 waits for a real console decision. Enter `y` to approve; any other input
rejects. Approval stays bound to the issuing `AgentSession`; the sample does not
disable approval validation. The action changes only an in-memory list, never a
real berth reservation or Microsoft 365 data.

```powershell
# Automated rehearsal exercises BOTH approval and rejection.
uv run python .\05_human_in_the_loop.py --smoke
```

### WorkIQ: a separate Microsoft 365 sign-in

Azure CLI login is for Foundry, **not** Microsoft 365 WorkIQ. The pinned standalone
WorkIQ CLI has its own cached account, EULA, license, tenant consent, and network
requirements. An already connected WorkIQ tool in an editor does not prove that
the standalone CLI is signed in.

If the demo reports a sign-in or EULA requirement, review the terms and complete
the relevant step yourself:

```powershell
node .\node_modules\@microsoft\workiq\bin\workiq.js auth login
# Only after reviewing and accepting the terms yourself:
node .\node_modules\@microsoft\workiq\bin\workiq.js accept-eula
```

These demos never accept terms or grant consent automatically. Set `WORKIQ_ACCOUNT`
in `.env` only if you need to choose a particular already cached account.
For licensing or administrator-consent errors, resolve the reported requirement
with your tenant administrator; Azure role assignments are not a substitute.

The default test asks WorkIQ to return a connection marker without searching
emails, files, calendar entries, Teams, or personal details. It verifies the
**integration and authentication**, not enterprise-search relevance.

For a real read-only workplace demonstration, explicitly supply a question:

```powershell
uv run python .\09_workiq.py --question "Summarize my meetings for today with source references."
```

**This can display private organizational content. Do not run that command on a
customer-facing screen using your work account without reviewing the data first.**
Only WorkIQ's `ask` tool is exposed; entity mutation, sharing, and EULA-acceptance
tools are excluded. Tenant-dependent retrieval failures are not hidden by fake data.

### DevUI

Start demo 10, open `http://127.0.0.1:8090`, and use the temporary bearer token
printed by DevUI if prompted. This local UI token is **not an Azure API key**;
Azure inference still uses Entra. The server binds to loopback only and keeps
API authentication enabled. Stop it with **Ctrl+C**.

Select **port-demo** and ask:

```text
When is berth B7 available and what is its maximum draft?
```

Select **foundry-chat** for normal conversation. There is no WorkIQ connection
in DevUI, so selecting its demo agents cannot expose your Microsoft 365 data.
The demos include a tested streaming adapter for the pinned DevUI beta, preventing
its final response snapshots from duplicating text and tool arguments.
If port 8090 is occupied:

```powershell
uv run python .\10_devui.py --port 8091
```

## Rehearse before a customer call

```powershell
uv run python .\smoke_test.py
```

This rehearses **00-10** with real calls using **the configured deployment**, including WorkIQ.
It exits nonzero if any demo fails. It verifies actual behavior, not imports:
tool execution, session isolation, all structured fields, both approval decisions,
each multi-agent participant, local MCP facts, and WorkIQ's returned connection marker.

For DevUI it temporarily starts a real HTTP server on an available loopback port,
checks the HTML interface and authentication, discovers the agents, executes a
tool-backed response, and verifies streamed chat. It stops its own server afterward.

The runner writes `artifacts\readiness.json` plus individual logs. Artifacts are
gitignored; WorkIQ tests never persist a real workplace question's answer.
`VALIDATION.md` records the checked-in snapshot from setup. Rerun the suite before
each presentation: cached authentication, tenant policy, preview packages, network,
model availability, and throttling can change.

```powershell
# Recheck selected demos; this does not overwrite the full-suite report.
uv run python .\smoke_test.py --only 05 08 09 10

# Local code checks
uv run ruff check .
uv run pytest
```

See `SOURCES.md` for exact upstream paths, revision, license, and adaptations.

## Hosted demos 11-12

These are two independent azd projects. Each includes its own `azure.yaml`, source,
and pinned direct `requirements.txt` dependencies. No Docker or ACR is required:
Foundry builds the Python 3.13 code remotely. Hosted samples use the same Agent
Framework versions as the local collection; the root `uv.lock` supports local rehearsal.
Remote builds resolve transitive dependencies separately from that Windows-only lock.

Install [Azure Developer CLI](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd),
then sign in yourself and install the hosting/toolbox extensions:

```powershell
azd auth login --tenant-id <your-tenant-id>
azd extension install azure.ai.agents
azd extension install azure.ai.toolboxes
```

Configure **each** project using your existing Foundry project. These commands do
not create a Foundry project or model. Start with demo 11; repeat with
`$demo = ".\12_hosted_toolbox"` and a distinct local environment name for demo 12.

```powershell
$demo = ".\11_hosted_basic"
azd env new customer-demo-11 -C $demo --subscription <your-subscription-id> --location <your-project-region> --no-prompt
azd env set AZURE_AI_PROJECT_ENDPOINT "https://your-foundry-resource.services.ai.azure.com/api/projects/your-project" -C $demo
azd env set AZURE_AI_PROJECT_ID "<your-project-ARM-resource-id>" -C $demo
azd env set AZURE_TENANT_ID "<your-tenant-id>" -C $demo
azd env set AZURE_AI_MODEL_DEPLOYMENT_NAME "<your-existing-model-deployment>" -C $demo
```

Keep the deployment name aligned with `FOUNDRY_MODEL` in your root `.env`.
azd stores these project-specific values under ignored `.azure` directories.
The YAML contains no personal project, subscription, tenant, or model defaults.
Use a project/region with hosted-agent availability and sufficient deployment permissions.

### Local rehearsal

From the repository root, demo 11 needs only the configured `.env` and Azure CLI
sign-in. It binds to loopback at port 8088; stop it with **Ctrl+C**.

```powershell
uv run python .\11_hosted_basic\src\agent-framework-agent-basic-responses\main.py
```

In another terminal:

```powershell
azd ai agent invoke demo-11-hosted-basic -C .\11_hosted_basic --local "Explain berth planning in two sentences."
```

Demo 12 requires a real toolbox, even when the agent runs locally. The following
**creates a dedicated Azure toolbox** exposing only public Microsoft Learn tools;
it does not connect to WorkIQ, private documents, GitHub credentials, or write APIs.
Only run it when you intend to create that resource.

```powershell
azd deploy demo-12-learn-tools -C .\12_hosted_toolbox --no-prompt
azd ai toolbox show demo-12-learn-tools -C .\12_hosted_toolbox --output json
$env:TOOLBOX_NAME = "demo-12-learn-tools"
uv run python .\12_hosted_toolbox\src\agent-framework-agent-with-foundry-toolbox-responses\main.py
```

Alternatively, set `TOOLBOX_ENDPOINT` to the real MCP endpoint returned by
`toolbox show`; it takes precedence over `TOOLBOX_NAME`. Never paste bearer tokens
into `.env` or prompts. Local `/responses` is loopback-only but **not HTTP-authenticated**:
do not expose or tunnel this development server.

The separate automated rehearsal starts/stops both local hosts and makes real
inference/tool calls. It does **not** create or deploy resources:

```powershell
$env:TOOLBOX_NAME = "demo-12-learn-tools"
uv run python .\smoke_test_hosted.py
# Or just the basic host, without a toolbox prerequisite:
uv run python .\smoke_test_hosted.py --only 11
```

It verifies stored-response retrieval, random-reference recall, fresh-request
isolation, exact SSE text, an actual toolbox call, and a Learn citation. Its
ignored report is `artifacts\readiness-hosted-local.json`, not a cloud-deployment result.

### Deploy and demonstrate in Foundry

These commands create **billable hosted agent versions** in your selected project.
Demo 12 depends on the toolbox above. They do not provision a new model or project.

```powershell
azd deploy demo-11-hosted-basic -C .\11_hosted_basic --no-prompt
azd deploy demo-12-hosted-toolbox -C .\12_hosted_toolbox --no-prompt
azd ai agent show demo-11-hosted-basic -C .\11_hosted_basic --output json
azd ai agent show demo-12-hosted-toolbox -C .\12_hosted_toolbox --output json
azd ai agent invoke demo-11-hosted-basic -C .\11_hosted_basic --new-session "Explain berth planning briefly."
azd ai agent invoke demo-12-hosted-toolbox -C .\12_hosted_toolbox --new-session "Search Microsoft Learn for Foundry hosted-agent managed identity and cite the documentation."
```

Open the **playground URL returned by `agent show`** for the customer walkthrough.
The server uses request-owned clients and propagates the hosting request context.
The deployed identity obtains Entra tokens; no CLI login or API key is packaged.
The platform identity is distinct from your interactive CLI identity and the project
managed identity. If it needs additional access, grant only the required scoped RBAC
role after reviewing the error; the samples do not silently assign roles.

Responses history is managed by the host, not a second model-side history store.
`previous_response_id` and conversation history require the same hosted sandbox;
azd manages its saved session/conversation. Use `--new-session` to reset. This demo
does not promise durable in-flight recovery after a crash. Keep synthetic inputs
on customer screens.

Each redeploy creates an immutable version, and toolbox changes create versions
too. Stop/delete demo sessions and remove the demo agents/toolbox in Foundry when
finished to avoid leaving billable runtime resources. Do not delete the shared
project or existing model deployment. Optional evaluations are not run automatically;
use `azd ai eval generate` when you decide to set them up.
If Application Insights is configured, hosted traces can take 1-5 minutes to appear.

## Sharing and license

The samples are MIT-licensed; see `LICENSE` and `SOURCES.md` for upstream attribution.
WorkIQ is a separate dependency under its own terms.

Never commit `.env`, credentials, generated logs, or `artifacts\`. They may contain
project identifiers, local paths, temporary DevUI tokens, and organizational data.
The ignore rules exclude local configuration, dependencies, caches, and reports.
Share the Git repository, not a zip of the entire working folder.
