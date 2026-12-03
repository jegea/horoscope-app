
import httpx
import pytest

from app.llm.providers.openrouter import (
    OPENROUTER_URL,
    OpenRouterClient,
    OpenRouterError,
)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        "app.llm.providers.openrouter.settings.openrouter_api_key",
        "test-api-key",
    )
    monkeypatch.setattr(
        "app.llm.providers.openrouter.settings.llm_model",
        "test-model",
    )

    return OpenRouterClient()


def make_response(status_code=200, json=None, content=None):
    request = httpx.Request("POST", OPENROUTER_URL)

    if content is not None:
        return httpx.Response(
            status_code,
            content=content,
            request=request,
        )

    return httpx.Response(
        status_code,
        json=json,
        request=request,
    )


def test_generate_text_returns_response_content(client, monkeypatch):
    response = make_response(
        json={
            "choices": [
                {
                    "message": {
                        "content": "  Generated text  ",
                    }
                }
            ]
        }
    )

    def mock_post(url, **kwargs):
        assert url == OPENROUTER_URL
        assert kwargs["headers"]["Authorization"] == "Bearer test-api-key"
        assert kwargs["headers"]["Content-Type"] == "application/json"
        assert kwargs["json"]["model"] == "test-model"
        assert kwargs["json"]["messages"] == [
            {
                "role": "user",
                "content": "Test prompt",
            }
        ]
        assert kwargs["timeout"] == 60.0

        return response

    monkeypatch.setattr(
        "app.llm.providers.openrouter.httpx.post",
        mock_post,
    )

    result = client.generate_text("Test prompt")

    assert result == "Generated text"


def test_generate_text_fails_when_api_key_is_missing(
    client,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.llm.providers.openrouter.settings.openrouter_api_key",
        None,
    )

    def mock_post(*args, **kwargs):
        pytest.fail("HTTP request should not be made")

    monkeypatch.setattr(
        "app.llm.providers.openrouter.httpx.post",
        mock_post,
    )

    with pytest.raises(
        OpenRouterError,
        match="API key is not configured",
    ):
        client.generate_text("Test prompt")


def test_generate_text_handles_http_errors(client, monkeypatch):
    response = make_response(
        status_code=429,
        json={
            "error": {
                "message": "Rate limit exceeded",
                "metadata": {
                    "provider_name": "Test Provider",
                    "raw": "Provider rate limit",
                },
            }
        },
    )

    monkeypatch.setattr(
        "app.llm.providers.openrouter.httpx.post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(
        OpenRouterError,
        match="HTTP 429: Provider rate limit",
    ):
        client.generate_text("Test prompt")


def test_generate_text_handles_http_errors_without_json(
    client,
    monkeypatch,
):
    response = make_response(
        status_code=500,
        content=b"Internal server error",
    )

    monkeypatch.setattr(
        "app.llm.providers.openrouter.httpx.post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(
        OpenRouterError,
        match="HTTP 500: Unknown error",
    ):
        client.generate_text("Test prompt")


def test_generate_text_handles_connection_errors(
    client,
    monkeypatch,
):
    request = httpx.Request("POST", OPENROUTER_URL)

    def mock_post(*args, **kwargs):
        raise httpx.ConnectError(
            "Connection failed",
            request=request,
        )

    monkeypatch.setattr(
        "app.llm.providers.openrouter.httpx.post",
        mock_post,
    )

    with pytest.raises(
        OpenRouterError,
        match="Could not connect to OpenRouter",
    ):
        client.generate_text("Test prompt")


def test_generate_text_handles_unexpected_response(
    client,
    monkeypatch,
):
    response = make_response(json={"unexpected": "response"})

    monkeypatch.setattr(
        "app.llm.providers.openrouter.httpx.post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(
        OpenRouterError,
        match="unexpected response",
    ):
        client.generate_text("Test prompt")


@pytest.mark.parametrize(
    "content",
    ["", "   ", None, 123],
)
def test_generate_text_rejects_empty_or_invalid_content(
    client,
    monkeypatch,
    content,
):
    response = make_response(
        json={
            "choices": [
                {
                    "message": {
                        "content": content,
                    }
                }
            ]
        }
    )

    monkeypatch.setattr(
        "app.llm.providers.openrouter.httpx.post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(
        OpenRouterError,
        match="empty response",
    ):
        client.generate_text("Test prompt")
