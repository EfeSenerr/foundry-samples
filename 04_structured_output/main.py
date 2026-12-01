# Copyright (c) Microsoft. All rights reserved.
# Adapted from providers/openai/client_with_structured_output.py; see README.md in this folder.
"""Extract a typed, validated object instead of parsing free-form model prose."""

from typing import Literal

from agent_framework import Agent
from pydantic import BaseModel, ConfigDict, Field

from demo_support import create_client, require, run_demo


class Arrival(BaseModel):
    model_config = ConfigDict(extra="forbid")

    vessel: str
    containers: int = Field(ge=0)
    berth: str
    priority: Literal["normal", "urgent"]


async def main() -> None:
    async with create_client() as client:
        agent = Agent(
            client=client,
            name="arrival-extractor",
            instructions="Extract only the supplied synthetic arrival facts.",
        )
        response = await agent.run(
            "Synthetic notice: MV Aurora brings 120 containers to berth B7. Priority is urgent.",
            options={"response_format": Arrival},
        )
        require(isinstance(response.value, Arrival), "Foundry did not return a parsed Arrival object.")
        arrival = response.value
        require(
            arrival.vessel == "MV Aurora"
            and arrival.containers == 120
            and arrival.berth == "B7"
            and arrival.priority == "urgent",
            f"Extracted facts did not match the synthetic notice: {arrival}",
        )
        print(arrival.model_dump_json(indent=2))
        print("\nPASS: all four fields validated, including schema constraints.")


if __name__ == "__main__":
    run_demo(main)
