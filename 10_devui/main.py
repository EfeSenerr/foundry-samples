# Copyright (c) Microsoft. All rights reserved.
# Adapted from devui/in_memory_mode.py; see README.md in this folder.
"""Serve a conversational agent and tool-enabled agent in the local Agent Framework DevUI."""

import argparse
import logging

from agent_framework import Agent, tool
from agent_framework.devui import serve

from demo_support import MODEL, PROJECT_ENDPOINT, AppendOnlyStreaming, create_client


@tool(approval_mode="never_require")
def get_berth_status(berth: str) -> str:
    """Return synthetic berth information, not a live operational feed."""
    if berth.upper() != "B7":
        raise ValueError(f"Unknown synthetic berth: {berth}. Try B7.")
    return "SYNTHETIC DATA: Berth B7 available at 14:30 UTC. Maximum draft: 12.5 metres."


def create_entities() -> list[Agent]:
    client = create_client()
    return [
        Agent(
            client=client,
            name="port-demo",
            description="Synthetic port data with visible Python tool calls. Try: Is berth B7 available?",
            instructions="Use the berth tool for berth questions. Label synthetic data. Keep replies brief.",
            tools=[get_berth_status],
            middleware=[AppendOnlyStreaming()],
        ),
        Agent(
            client=client,
            name="foundry-chat",
            description="General conversational agent using Luna and Entra.",
            instructions="You are a concise, helpful assistant. Do not claim access to real port data.",
            middleware=[AppendOnlyStreaming()],
        ),
    ]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8090)
    args = parser.parse_args()
    print(f"Foundry: {PROJECT_ENDPOINT}\nDeployment: {MODEL}")
    print(f"DevUI: http://127.0.0.1:{args.port} (loopback only; Ctrl+C to stop)")
    serve(
        entities=create_entities(),
        port=args.port,
        host="127.0.0.1",
        auto_open=False,
        instrumentation_enabled=False,
    )


if __name__ == "__main__":
    main()
