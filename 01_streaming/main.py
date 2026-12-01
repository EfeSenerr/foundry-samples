# Copyright (c) Microsoft. All rights reserved.
# Adapted from providers/foundry/foundry_chat_client_basic.py; see README.md in this folder.
"""Stream visible text as it arrives, rather than waiting for the whole answer."""

from agent_framework import Agent

from demo_support import AppendOnlyStreaming, create_client, require, run_demo


async def main() -> None:
    async with create_client() as client:
        agent = Agent(
            client=client,
            name="streaming-guide",
            instructions="Explain things clearly in at most three short sentences.",
            middleware=[AppendOnlyStreaming()],
        )
        chunks: list[str] = []
        async for update in agent.run("Explain what an AI agent is to a port operations manager.", stream=True):
            if update.text:
                chunks.append(update.text)
                print(update.text, end="", flush=True)
        require(bool("".join(chunks).strip()), "No visible text arrived over the stream.")
        print(f"\n\nPASS: received {len(chunks)} nonempty streaming text updates.")


if __name__ == "__main__":
    run_demo(main)
