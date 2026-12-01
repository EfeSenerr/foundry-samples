# Copyright (c) Microsoft. All rights reserved.
# Adapted from 01-get-started/01_hello_agent.py; see README.md in this folder.
"""One prompt, one Foundry response, authenticated with Entra."""

from agent_framework import Agent

from demo_support import create_client, require, run_demo, show_response


async def main() -> None:
    async with create_client() as client:
        agent = Agent(
            client=client,
            name="hello-foundry",
            instructions="You are a friendly assistant. Answer briefly.",
        )
        response = await agent.run("What is the capital of France? Include the city name.")
        text = show_response(response)
        require("paris" in text.lower(), "Expected Paris in the model's answer.")
        print("\nPASS: Entra-authenticated Foundry inference.")


if __name__ == "__main__":
    run_demo(main)
