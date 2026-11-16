import asyncio
import importlib.util
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import httpx
import pytest

import smoke_test_hosted as hosted


@pytest.mark.parametrize("number", ["11", "12"])
@pytest.mark.parametrize("is_hosted", [False, True])
@pytest.mark.parametrize("subscription", ["test-subscription", ""])
def test_host_selects_only_the_intended_entra_credential_and_closes_clients(
    monkeypatch, number, is_hosted, subscription
):
    spec = importlib.util.spec_from_file_location(f"hosted_demo_{number}", hosted.HOSTED_DEMOS[number])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setenv("FOUNDRY_PROJECT_ENDPOINT", "https://example.services.ai.azure.com/api/projects/demo")
    monkeypatch.setenv("AZURE_AI_MODEL_DEPLOYMENT_NAME", "test-model")
    monkeypatch.setenv("AZURE_SUBSCRIPTION_ID", subscription)
    monkeypatch.setenv("AZURE_TENANT_ID", "test-tenant")
    monkeypatch.setenv("FOUNDRY_AGENT_INSTANCE_CLIENT_ID", "test-agent-identity")
    monkeypatch.setenv("TOOLBOX_NAME", "test-toolbox")
    monkeypatch.setattr(module.AgentConfig, "from_env", lambda: SimpleNamespace(is_hosted=is_hosted))
    monkeypatch.setattr(
        module, "get_request_context", lambda: SimpleNamespace(platform_headers=lambda: {"test": "header"})
    )
    cli, managed = Mock(), Mock()
    monkeypatch.setattr(module, "AzureCliCredential", cli)
    monkeypatch.setattr(module, "ManagedIdentityCredential", managed)
    credential = managed.return_value if is_hosted else cli.return_value
    credential.close = AsyncMock()

    class Client:
        def __init__(self, **kwargs):
            self.kwargs = kwargs
            self.project_client = SimpleNamespace(close=AsyncMock())
            self.client = SimpleNamespace(close=AsyncMock())

    monkeypatch.setattr(module, "FoundryChatClient", Client)
    monkeypatch.setattr(module, "Agent", lambda **kwargs: SimpleNamespace(**kwargs))
    if number == "12":
        monkeypatch.setattr(module, "FoundryToolbox", Mock())
    agent = module.create_agent()
    if is_hosted:
        managed.assert_called_once_with(client_id="test-agent-identity")
        cli.assert_not_called()
    else:
        cli.assert_called_once_with(
            tenant_id=None if subscription else "test-tenant", subscription=subscription or None
        )
        managed.assert_not_called()
    assert agent.client.kwargs["default_headers"] == {"test": "header"}

    async def close_agent_client():
        async with agent.client:
            pass

    asyncio.run(close_agent_client())
    credential.close.assert_awaited_once()
    agent.client.project_client.close.assert_awaited_once()
    agent.client.client.close.assert_awaited_once()


def test_completed_rejects_failed_response_even_with_visible_text():
    with pytest.raises(RuntimeError, match="did not complete"):
        hosted.completed({"status": "failed", "output": [{"type": "message", "content": []}]})


@pytest.mark.parametrize("result_kind", ["error", "plain-error", "success"])
def test_toolbox_rehearsal_requires_matching_successful_tool_result(monkeypatch, tmp_path, result_kind):
    (tmp_path / "artifacts").mkdir()
    monkeypatch.setattr(hosted, "ROOT", tmp_path)
    payload = {
        "status": "completed",
        "output": [
            {
                "type": "function_call",
                "name": "microsoft_learn___microsoft_docs_search",
                "call_id": "call-search",
                "status": "completed",
            },
            {
                "type": "function_call_output",
                "call_id": "call-search",
                "status": "completed",
                "output": (
                    "Error: Function failed."
                    if result_kind == "plain-error"
                    else json.dumps(
                        {"results": [{"contentUrl": "https://learn.microsoft.com/azure/foundry/"}]}
                        if result_kind == "success"
                        else {"error": "Search failed"}
                    )
                ),
            },
            {
                "type": "message",
                "content": [{"type": "output_text", "text": "See https://learn.microsoft.com/azure/foundry/"}],
            },
        ],
    }
    with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload))) as client:
        client.base_url = "http://127.0.0.1:8088"
        if result_kind == "success":
            hosted.check_toolbox(client)
            assert (tmp_path / "artifacts" / "12_hosted_toolbox.response.json").exists()
        elif result_kind == "error":
            with pytest.raises(RuntimeError, match="no successful documentation result"):
                hosted.check_toolbox(client)
        else:
            with pytest.raises(RuntimeError, match="Error: Function failed"):
                hosted.check_toolbox(client)
