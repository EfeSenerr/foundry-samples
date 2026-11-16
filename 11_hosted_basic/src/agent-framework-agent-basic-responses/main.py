# Copyright (c) Microsoft. All rights reserved.
"""Demo 11: a Responses API agent, locally or hosted in Microsoft Foundry."""

from __future__ import annotations

import asyncio
import os
from contextlib import AsyncExitStack
from types import TracebackType

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from agent_framework_foundry_hosting import ResponsesHostServer
from azure.ai.agentserver.core import AgentConfig, get_request_context
from azure.identity.aio import AzureCliCredential, ManagedIdentityCredential
from dotenv import load_dotenv


def create_agent() -> Agent:
    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    model = os.environ.get("AZURE_AI_MODEL_DEPLOYMENT_NAME") or os.environ["FOUNDRY_MODEL"]
    subscription = os.environ.get("AZURE_SUBSCRIPTION_ID") or None
    credential = (
        ManagedIdentityCredential(client_id=os.environ.get("FOUNDRY_AGENT_INSTANCE_CLIENT_ID"))
        if AgentConfig.from_env().is_hosted
        else AzureCliCredential(
            tenant_id=None if subscription else os.environ.get("AZURE_TENANT_ID"),
            subscription=subscription,
        )
    )

    class RequestClient(FoundryChatClient):
        async def __aenter__(self) -> RequestClient:
            return self

        async def __aexit__(
            self, exc_type: type[BaseException] | None, exc_value: BaseException | None, traceback: TracebackType | None
        ) -> None:
            async with AsyncExitStack() as cleanup:
                cleanup.push_async_callback(credential.close)
                cleanup.push_async_callback(self.project_client.close)
                cleanup.push_async_callback(self.client.close)

    return Agent(
        client=RequestClient(
            project_endpoint=endpoint,
            model=model,
            credential=credential,
            default_headers=get_request_context().platform_headers(),
        ),
        instructions=(
            "You explain port operations in brief, plain language. "
            "All vessel, berth, and shipment examples are synthetic, not live operational data. "
            "Remember references supplied in the current conversation. "
            "Follow requests for exact text literally."
        ),
    )


async def main() -> None:
    load_dotenv()
    server = ResponsesHostServer(agent=create_agent, history_source="agent_server")
    await server.run_async(host="0.0.0.0" if AgentConfig.from_env().is_hosted else "127.0.0.1")


if __name__ == "__main__":
    asyncio.run(main())
