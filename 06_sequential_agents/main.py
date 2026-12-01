# Copyright (c) Microsoft. All rights reserved.
# Adapted from 01-get-started/05b_functional_workflow_with_agents.py; see README.md in this folder.
"""Planner -> reviewer: explicitly pass the visible plan between two agents."""

from agent_framework import Agent, workflow

from demo_support import create_client, require, run_demo, show_response


async def main() -> None:
    async with create_client() as client:
        planner = Agent(
            client=client,
            name="planner",
            instructions=(
                "Propose a synthetic vessel arrival plan in three short bullets. "
                "Include berth, arrival time, and an operational dependency. Do not invent live data."
            ),
        )
        reviewer = Agent(
            client=client,
            name="reviewer",
            instructions=(
                "Review the supplied plan. Mention its specific berth and time, "
                "identify one operational risk, and suggest one mitigation. Use at most 80 words."
            ),
        )

        @workflow
        async def arrival_workflow(notice: str) -> str:
            plan = await planner.run(notice)
            print("[planner]")
            plan_text = show_response(plan)
            # Handoff visible text, not provider-specific reasoning/state identifiers.
            review = await reviewer.run(f"Review this synthetic arrival plan:\n\n{plan_text}")
            print("\n[reviewer]")
            review_text = show_response(review)
            require("B7" in review_text and "14:30" in review_text, "The reviewer lost the plan's berth or time.")
            return f"[planner]\n{plan_text}\n\n[reviewer]\n{review_text}"

        result = await arrival_workflow.build().run(
            "Synthetic scenario: MV Aurora, berth B7 available at 14:30 UTC, pilot confirmation pending."
        )
        outputs = result.get_outputs()
        require(len(outputs) == 1 and isinstance(outputs[0], str), "Unexpected functional workflow output.")
        require("[planner]" in outputs[0] and "[reviewer]" in outputs[0], "Missing agent outputs.")
        print("\nPASS: both agents completed the sequential workflow.")


if __name__ == "__main__":
    run_demo(main)
