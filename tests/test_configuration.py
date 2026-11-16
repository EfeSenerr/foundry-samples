from unittest.mock import Mock

import pytest

import demo_support


@pytest.mark.parametrize(
    ("endpoint", "model", "missing"),
    [
        ("", "demo-model", "FOUNDRY_PROJECT_ENDPOINT"),
        ("https://example.services.ai.azure.com/api/projects/demo", "", "FOUNDRY_MODEL"),
        (
            "https://your-foundry-resource.services.ai.azure.com/api/projects/your-project",
            "demo-model",
            "FOUNDRY_PROJECT_ENDPOINT",
        ),
        ("https://example.services.ai.azure.com/api/projects/demo", "your-model-deployment", "FOUNDRY_MODEL"),
    ],
)
def test_missing_configuration_fails_before_authentication(monkeypatch, endpoint, model, missing):
    monkeypatch.setattr(demo_support, "PROJECT_ENDPOINT", endpoint)
    monkeypatch.setattr(demo_support, "MODEL", model)
    credential = Mock()
    monkeypatch.setattr(demo_support, "AzureCliCredential", credential)
    with pytest.raises(RuntimeError, match=missing):
        demo_support.create_client()
    credential.assert_not_called()


def test_customer_configuration_is_forwarded_without_a_default_subscription(monkeypatch):
    endpoint = "https://example.services.ai.azure.com/api/projects/demo"
    monkeypatch.setattr(demo_support, "PROJECT_ENDPOINT", endpoint)
    monkeypatch.setattr(demo_support, "MODEL", "demo-model")
    monkeypatch.setattr(demo_support, "SUBSCRIPTION", None)
    credential = Mock()
    client = Mock()
    monkeypatch.setattr(demo_support, "AzureCliCredential", credential)
    monkeypatch.setattr(demo_support, "FoundryChatClient", client)
    assert demo_support.create_client() is client.return_value
    assert credential.call_args.kwargs["subscription"] is None
    client.assert_called_once_with(project_endpoint=endpoint, model="demo-model", credential=credential.return_value)


@pytest.mark.parametrize("subscription", ["test-subscription", None])
def test_cli_token_request_never_combines_subscription_and_tenant(monkeypatch, subscription):
    monkeypatch.setattr(demo_support, "PROJECT_ENDPOINT", "https://example.services.ai.azure.com/api/projects/demo")
    monkeypatch.setattr(demo_support, "MODEL", "demo-model")
    monkeypatch.setattr(demo_support, "SUBSCRIPTION", subscription)
    monkeypatch.setenv("AZURE_TENANT_ID", "test-tenant")
    credential = Mock()
    monkeypatch.setattr(demo_support, "AzureCliCredential", credential)
    monkeypatch.setattr(demo_support, "FoundryChatClient", Mock())
    demo_support.create_client()
    assert credential.call_args.kwargs["subscription"] == subscription
    assert credential.call_args.kwargs["tenant_id"] == (None if subscription else "test-tenant")
