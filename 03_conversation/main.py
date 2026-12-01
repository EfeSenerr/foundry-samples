# Copyright (c) Microsoft. All rights reserved.
# Adapted from 01-get-started/03_multi_turn.py; see README.md in this folder.
"""Reuse a local agent session across turns, then show session isolation."""

import secrets

from agent_framework import Agent

from demo_support import create_client, require, run_demo, show_response


async def main() -> None:
    reference = f"DEMO-{secrets.token_hex(4).upper()}"
    async with create_client() as client:
        agent = Agent(
            client=client,
            name="conversation-memory",
            instructions="Keep replies brief. Recall facts only from this conversation; never invent references.",
        )
        session = agent.create_session()
        print(f"Turn 1: Remember that my synthetic shipment reference is {reference}.")
        show_response(await agent.run(f"My synthetic shipment reference is {reference}. Remember it.", session=session))
        print("\nTurn 2: What is my shipment reference?")
        answer = show_response(await agent.run("What is my shipment reference?", session=session))
        require(reference in answer, "The shared session did not retain the random shipment reference.")
        
        print("\nFresh session: What is my shipment reference?")
        fresh = show_response(await agent.run("What is my shipment reference?", session=agent.create_session()))
        require(reference not in fresh, "The shipment reference leaked into a different session.")
        print("\nPASS: shared-session recall and fresh-session isolation.")


if __name__ == "__main__":
    run_demo(main)
