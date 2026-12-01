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

Every demo has its own numbered folder and README with run instructions,
adaptation notes, and a link to the **current upstream sample on `main`**.
The original revision is linked alongside it for provenance; the installed
dependencies remain pinned.

Run commands from the **repository root**. Demos 00-10 use `python -m` so they
can import shared root configuration without copying helpers into every folder.
All port, vessel, and container records are
**synthetic**, clearly labeled as such. They are not live operational data.

| # | Demo | Run | What to show |
|---|---|---|---|
| 00 | [Basic agent](00_basic/README.md) | `uv run python -m 00_basic.main` | One prompt and a real model response using Entra. |
| 01 | [Streaming](01_streaming/README.md) | `uv run python -m 01_streaming.main` | Visible text arrives incrementally. |
| 02 | [Function tools](02_function_tools/README.md) | `uv run python -m 02_function_tools.main` | A Python tool supplies berth availability and draft. |
| 03 | [Conversation](03_conversation/README.md) | `uv run python -m 03_conversation.main` | A random shipment reference survives a follow-up but not a fresh session. |
| 04 | [Structured output](04_structured_output/README.md) | `uv run python -m 04_structured_output.main` | A notice becomes a typed, validated JSON object. |
| 05 | [Human in the loop](05_human_in_the_loop/README.md) | `uv run python -m 05_human_in_the_loop.main` | Pause, inspect tool arguments, approve or reject a simulated reservation. |
| 06 | [Sequential agents](06_sequential_agents/README.md) | `uv run python -m 06_sequential_agents.main` | A functional workflow passes a planner's text to a reviewer. |
| 07 | [Parallel agents](07_parallel_agents/README.md) | `uv run python -m 07_parallel_agents.main` | Operations, customer service, and risk specialists assess the same scenario. |
| 08 | [Local MCP server](08_local_mcp/README.md) | `uv run python -m 08_local_mcp.main` | Start a separate stdio server, discover two tools, and ground the response in their results. |
| 09 | [WorkIQ](09_workiq/README.md) | `uv run python -m 09_workiq.main` | The agent calls the standalone WorkIQ MCP server; the default check requests no workplace data. |
| 10 | [DevUI](10_devui/README.md) | `uv run python -m 10_devui.main` | Chat and inspect tool calls in a browser at `http://127.0.0.1:8090`. |
| 11 | [Hosted basics](11_hosted_basic/README.md) | [Hosted setup below](#hosted-demos-11-12) | The same agent behind a Responses endpoint: streaming, stored responses, and conversation history. |
| 12 | [Hosted Foundry Toolbox](12_hosted_toolbox/README.md) | [Hosted setup below](#hosted-demos-11-12) | A hosted agent calls centrally managed Microsoft Learn tools and cites documentation. |

For a short customer walkthrough: **00 -> 02 -> 05 -> 06 -> 08 -> 10**.

Demo 09 is a custom WorkIQ integration based on the upstream local-MCP pattern,
not a copied WorkIQ example.

Details such as approval decisions, separate WorkIQ sign-in, and DevUI token
login live in the corresponding demo READMEs.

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
Rerun the suite before each presentation: cached authentication, tenant policy, preview packages, network,
model availability, and throttling can change.

```powershell
# Recheck selected demos; this does not overwrite the full-suite report.
uv run python .\smoke_test.py --only 05 08 09 10

# Local code checks
uv run ruff check .
uv run pytest
```

Each demo README explains its checks and limitations alongside its upstream links.
Live checks are not a guarantee of production readiness or future service availability.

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

The samples are MIT-licensed; see [LICENSE](LICENSE) and each demo's README for
upstream attribution. Shared configuration, streaming middleware, local MCP server,
smoke runners, and regression tests are supporting code added for this collection.
WorkIQ is a separate dependency under its own terms.

Never commit `.env`, credentials, generated logs, or `artifacts\`. They may contain
project identifiers, local paths, temporary DevUI tokens, and organizational data.
The ignore rules exclude local configuration, dependencies, caches, and reports.
Share the Git repository, not a zip of the entire working folder.
