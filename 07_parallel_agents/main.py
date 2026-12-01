# Copyright (c) Microsoft. All rights reserved.
# Adapted from orchestrations/concurrent_agents.py; see README.md in this folder.
"""Fan out one scenario to three specialist agents, then aggregate their responses."""

from agent_framework import Agent, AgentResponse
from agent_framework.orchestrations import ConcurrentBuilder

from demo_support import create_client, require, run_demo


async def main() -> None:
    async with create_client() as client:
        specialists = [
            Agent(
                client=client,
                name=name,
                instructions=f"You are the {role}. Give two concise recommendations for the synthetic scenario.",
            )
            for name, role in [
                ("operations", "port operations planner"),
                ("customer-service", "customer communications specialist"),
                ("risk", "operational risk reviewer"),
            ]
        ]
        workflow = ConcurrentBuilder(participants=specialists).build()
        result = await workflow.run(
            "Synthetic scenario: a container vessel is two hours late; its berth and crane slots overlap "
            "with another arrival. Do not claim access to real operational systems."
        )
        authors: set[str] = set()
        for output in result.get_outputs():
            require(isinstance(output, AgentResponse), "Unexpected parallel workflow output type.")
            for message in output.messages:
                if message.role == "assistant" and message.text:
                    authors.add(message.author_name or "")
                    print(f"\n[{message.author_name}]\n{message.text}")
        require(
            {"operations", "customer-service", "risk"} <= authors,
            f"The parallel workflow did not produce all three specialists: {authors}",
        )
        print("\nPASS: all three specialist outputs returned through fan-out/fan-in.")


if __name__ == "__main__":
    run_demo(main)
