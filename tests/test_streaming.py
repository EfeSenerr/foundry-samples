import asyncio
from unittest.mock import Mock

import pytest
from agent_framework import Agent, AgentContext, AgentResponseUpdate, Content

from demo_support import AppendOnlyStreaming


async def apply_stream_updates(updates):
    context = AgentContext(agent=Mock(spec=Agent), messages=[], stream=True)

    async def call_next():
        return None

    await AppendOnlyStreaming().process(context, call_next)
    transform = context.stream_transform_hooks[0]
    return [transform(update) for update in updates]


def test_final_text_snapshot_is_not_displayed_twice():
    updates = [
        AgentResponseUpdate(message_id="m1", contents=[Content.from_text("Hel", merge_mode="append")]),
        AgentResponseUpdate(message_id="m1", contents=[Content.from_text("lo", merge_mode="append")]),
        AgentResponseUpdate(message_id="m1", contents=[Content.from_text("Hello", merge_mode="replace")]),
    ]
    normalized = asyncio.run(apply_stream_updates(updates))
    assert "".join(update.text for update in normalized) == "Hello"
    assert updates[-1].contents[0].text == "Hello"
    assert updates[-1].contents[0].merge_mode == "replace"


def test_tool_argument_snapshots_are_not_duplicated_or_crossed_between_calls():
    updates = [
        AgentResponseUpdate(
            contents=[Content.from_function_call(call_id="a", name="lookup", arguments='{"id":', merge_mode="append")]
        ),
        AgentResponseUpdate(
            contents=[Content.from_function_call(call_id="b", name="lookup", arguments="{}", merge_mode="replace")]
        ),
        AgentResponseUpdate(
            contents=[
                Content.from_function_call(call_id="a", name="lookup", arguments='{"id":7}', merge_mode="replace")
            ]
        ),
    ]
    normalized = asyncio.run(apply_stream_updates(updates))
    arguments = {}
    for update in normalized:
        for content in update.contents:
            arguments[content.call_id] = arguments.get(content.call_id, "") + content.arguments
    assert arguments == {"a": '{"id":7}', "b": "{}"}


def test_separate_messages_and_usage_metadata_are_preserved():
    usage = Content.from_usage({"input_token_count": 2, "output_token_count": 1})
    updates = [
        AgentResponseUpdate(message_id="m1", contents=[Content.from_text("One", merge_mode="replace")]),
        AgentResponseUpdate(message_id="m2", contents=[Content.from_text("Two", merge_mode="replace"), usage]),
    ]
    normalized = asyncio.run(apply_stream_updates(updates))
    assert [update.text for update in normalized] == ["One", "Two"]
    assert normalized[1].contents[1] is usage


def test_incompatible_replacement_fails_instead_of_silently_corrupting_display():
    updates = [
        AgentResponseUpdate(message_id="m1", contents=[Content.from_text("old", merge_mode="append")]),
        AgentResponseUpdate(message_id="m1", contents=[Content.from_text("new", merge_mode="replace")]),
    ]
    with pytest.raises(RuntimeError, match="revised previous content"):
        asyncio.run(apply_stream_updates(updates))
