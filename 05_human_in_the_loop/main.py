# Copyright (c) Microsoft. All rights reserved.
# Adapted from tools/function_tool_with_approval_and_sessions.py; see README.md in this folder.
"""Pause a tool call for human approval. The action is an in-memory simulation only."""

import argparse
import asyncio

from agent_framework import Agent, Message, tool

from demo_support import create_client, require, run_demo, show_response


async def approval_demo(decision: bool | None) -> None:
    executed: list[str] = []

    @tool(approval_mode="always_require")
    def reserve_berth(vessel: str, berth: str) -> str:
        """Simulate a berth reservation in memory. Never contacts a real port system."""
        executed.append(f"{vessel}:{berth}")
        print(f"[SIMULATED ACTION EXECUTED] Reserved {berth} for {vessel}.")
        return f"SIMULATED RESERVATION: {berth} for {vessel}. No real system changed."

    async with create_client() as client:
        agent = Agent(
            client=client,
            name="approval-gated-port-agent",
            instructions=(
                "Use reserve_berth exactly once when asked to reserve. Never claim a reservation before "
                "the tool executes. If denied, stop and acknowledge the denial; do not retry. Keep replies brief."
            ),
            tools=[reserve_berth],
        )
        session = agent.create_session()
        result = await agent.run("Reserve berth B7 for MV Aurora in the simulation.", session=session)
        requests = result.user_input_requests
        require(len(requests) == 1, f"Expected exactly one approval request, received {len(requests)}.")
        require(not executed, "The action executed BEFORE human approval.")
        request = requests[0]
        require(request.function_call is not None, "Approval request is missing its function call.")
        print(f"Approval required: {request.function_call.name}({request.function_call.arguments})")
        if decision is None:
            answer = await asyncio.to_thread(input, "Approve this SIMULATED reservation? [y/N]: ")
            decision = answer.strip().lower() == "y"
        print(f"Decision: {'APPROVED' if decision else 'REJECTED'}")
        result = await agent.run(
            Message("user", [request.to_function_approval_response(approved=decision)]),
            session=session,
        )
        require(not result.user_input_requests, "The model unexpectedly requested approval again.")
        require(len(executed) == (1 if decision else 0), "Tool execution did not match the human decision.")
        show_response(result)
        print(f"\nPASS: approval binding preserved; action executed {len(executed)} time(s).")


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Exercise approve AND reject using synthetic actions.")
    args = parser.parse_args()
    if args.smoke:
        print("Automated APPROVAL case:")
        await approval_demo(True)
        print("\nAutomated REJECTION case:")
        await approval_demo(False)
    else:
        await approval_demo(None)


if __name__ == "__main__":
    run_demo(main)
