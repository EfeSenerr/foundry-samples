"""Shared Entra-only configuration and observable demo assertions."""

import asyncio
import os
from collections.abc import Awaitable, Callable
from copy import copy
from pathlib import Path

from agent_framework import AgentContext, AgentMiddleware, AgentResponse, AgentResponseUpdate, Content
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

PROJECT_ENDPOINT = os.getenv("FOUNDRY_PROJECT_ENDPOINT", "").strip()
MODEL = os.getenv("FOUNDRY_MODEL", "").strip()
SUBSCRIPTION = os.getenv("AZURE_SUBSCRIPTION_ID") or None


def validate_configuration() -> None:
    """Fail before authenticating if the presenter has not configured a project."""
    for name, value in [("FOUNDRY_PROJECT_ENDPOINT", PROJECT_ENDPOINT), ("FOUNDRY_MODEL", MODEL)]:
        if not value or "your-" in value:
            raise RuntimeError(f"Set {name} in your local .env file. Copy .env.example to .env to get started.")


def create_client() -> FoundryChatClient:
    """Use the signed-in Azure CLI account, never an API key or credential fallback."""
    validate_configuration()
    credential = AzureCliCredential(
        tenant_id=None if SUBSCRIPTION else os.getenv("AZURE_TENANT_ID"),
        subscription=SUBSCRIPTION,
        process_timeout=30,
    )
    return FoundryChatClient(
        project_endpoint=PROJECT_ENDPOINT,
        model=MODEL,
        credential=credential,
    )


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def show_response(response: AgentResponse) -> str:
    require(bool(response.text.strip()), "The model returned no visible answer.")
    print(response.text)
    return response.text


def function_results(response: AgentResponse) -> list[Content]:
    """Include actual tool results, not just model claims that a tool ran."""
    return [
        content for message in response.messages for content in message.contents if content.type == "function_result"
    ]


class AppendOnlyStreaming(AgentMiddleware):
    """Translate SDK replacement snapshots for append-only console/DevUI consumers."""

    async def process(self, context: AgentContext, call_next: Callable[[], Awaitable[None]]) -> None:
        seen: dict[tuple[str | None, str, str | None, int], str] = {}

        def transform(update: AgentResponseUpdate) -> AgentResponseUpdate:
            contents = []
            for content in update.contents:
                field = "text" if content.type == "text" else "arguments"
                if content.type not in {"text", "function_call"}:
                    contents.append(content)
                    continue
                value = content.text if field == "text" else content.arguments
                if not isinstance(value, str):
                    contents.append(content)
                    continue
                index = getattr(content.raw_representation, "content_index", 0)
                key = (update.message_id, content.type, content.call_id, index)
                previous = seen.get(key, "")
                delta = value
                if content.merge_mode == "replace":
                    require(
                        value.startswith(previous),
                        "A streaming replacement revised previous content; an append-only display cannot render it.",
                    )
                    delta = value[len(previous) :]
                seen[key] = previous + delta
                normalized = copy(content)
                if field == "text":
                    normalized.text = delta
                else:
                    normalized.arguments = delta
                normalized.merge_mode = "append"
                contents.append(normalized)
            normalized_update = copy(update)
            normalized_update.contents = contents
            return normalized_update

        if context.stream:
            # DevUI beta ignores merge_mode="replace" and otherwise duplicates final snapshots.
            context.stream_transform_hooks.append(transform)
        await call_next()


def run_demo(main: Callable[[], Awaitable[None]]) -> None:
    print(f"Foundry: {PROJECT_ENDPOINT}\nDeployment: {MODEL}\nAuthentication: Azure CLI / Entra\n")
    asyncio.run(main())
