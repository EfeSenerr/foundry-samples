# Copyright (c) Microsoft. All rights reserved.
# Adapted from 01-get-started/02_add_tools.py; see README.md in this folder.
"""The model calls a deterministic, read-only Python tool with synthetic port data."""

from agent_framework import Agent, tool

from demo_support import create_client, require, run_demo, show_response


async def main() -> None:
    calls: list[str] = []

    @tool(approval_mode="never_require")
    def get_berth_status(berth: str) -> str:
        """Return synthetic availability for berth B7. This is not a live port system."""
        require(berth.upper() == "B7", f"Unknown synthetic berth: {berth}")
        calls.append(berth)
        print(f"[Python tool executed] get_berth_status({berth})")
        return "SYNTHETIC DATA: Berth B7 is available at 14:30 UTC; maximum vessel draft is 12.5 metres."

    async with create_client() as client:
        agent = Agent(
            client=client,
            name="port-tools",
            instructions="Always use the berth tool for berth questions. Label the data synthetic. Answer briefly.",
            tools=[get_berth_status],
        )
        text = show_response(await agent.run("When is berth B7 available and what is its maximum draft?"))
        require(bool(calls), "The model did not execute the Python tool.")
        require("14:30" in text and "12.5" in text, "The answer omitted the tool's availability or draft.")
        print("\nPASS: real model -> Python tool -> grounded answer.")


if __name__ == "__main__":
    run_demo(main)
