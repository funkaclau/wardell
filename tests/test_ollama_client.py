import pytest
import requests

from wardell.ollama_client import OllamaClient
from wardell.provider_errors import (
    ProviderConnectionError,
    ProviderTimeoutError,
    ProviderResponseError,
)
from wardell.providers import ModelResponse, ToolCall, ToolDefinition


def test_chat_returns_model_response(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "Hello from Ollama!"
                }
            }

    def fake_post(*args, **kwargs):
        return FakeResponse()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    client = OllamaClient()

    answer = client.chat([
        {"role": "user", "content": "Hello"}
    ])

    assert answer == ModelResponse(content="Hello from Ollama!")



def test_chat_handles_timeout(monkeypatch):
    def fake_post(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    client = OllamaClient()

    with pytest.raises(ProviderTimeoutError):
        client.chat([])


def test_chat_handles_connection_error(monkeypatch):
    def fake_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    client = OllamaClient()

    with pytest.raises(ProviderConnectionError):
        client.chat([])


def test_chat_handles_http_error(monkeypatch):
    class FakeResponse:
        status_code = 400

        def raise_for_status(self):
            raise requests.exceptions.HTTPError(
                "Client error",
                response=self
            )

    def fake_post(*args, **kwargs):
        return FakeResponse()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    client = OllamaClient()

    with pytest.raises(ProviderResponseError):
        client.chat([])

def test_chat_handles_invalid_response(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"unexpected": "structure"}

    def fake_post(*args, **kwargs):
        return FakeResponse()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    client = OllamaClient()

    with pytest.raises(ProviderResponseError):
        client.chat([])

def test_chat_rejects_empty_response(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": ""
                }
            }

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        lambda *args, **kwargs: FakeResponse()
    )

    client = OllamaClient()

    with pytest.raises(ProviderResponseError):
        client.chat([])


def test_chat_rejects_whitespace_response(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "   "
                }
            }

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        lambda *args, **kwargs: FakeResponse()
    )

    client = OllamaClient()

    with pytest.raises(ProviderResponseError):
        client.chat([])

def test_chat_logs_timeout(monkeypatch, caplog):
    def fake_post(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    client = OllamaClient()

    with pytest.raises(ProviderTimeoutError):
        client.chat([])

    assert "Ollama request timed out." in caplog.text

def test_chat_logs_invalid_response(monkeypatch, caplog):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"content": ""}}

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        lambda *args, **kwargs: FakeResponse()
    )

    client = OllamaClient()

    with pytest.raises(ProviderResponseError):
        client.chat([])

    assert "Ollama returned an invalid response." in caplog.text

@pytest.mark.parametrize("value", [-1, 1.5, True, "2"])
def test_client_rejects_invalid_max_retries(value):
    with pytest.raises(ValueError):
        OllamaClient(max_retries=value)


@pytest.mark.parametrize(
    "value",
    [-1, float("inf"), float("nan"), True, "1"]
)
def test_client_rejects_invalid_retry_delay(value):
    with pytest.raises(ValueError):
        OllamaClient(retry_delay=value)

def test_chat_retries_after_timeout(monkeypatch):
    attempts = []
    delays = []

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "Hello from Wardell!"
                }
            }

    def fake_post(*args, **kwargs):
        attempts.append(1)

        if len(attempts) == 1:
            raise requests.exceptions.Timeout()

        return FakeResponse()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    monkeypatch.setattr(
        "wardell.ollama_client.time.sleep",
        lambda delay: delays.append(delay)
    )

    client = OllamaClient(max_retries=2, retry_delay=1.0)

    answer = client.chat([])

    assert answer == ModelResponse(content="Hello from Wardell!")
    assert len(attempts) == 2
    assert delays == [1.0]

def test_chat_uses_configured_timeout(monkeypatch):
    received = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"content": "Hello"}}

    def fake_post(*args, **kwargs):
        received.update(kwargs)
        return FakeResponse()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    client = OllamaClient(timeout=45)

    client.chat([])

    assert received["timeout"] == 45

def test_chat_uses_exponential_backoff(monkeypatch):
    attempts = []
    delays = []

    def fake_post(*args, **kwargs):
        attempts.append(1)
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    monkeypatch.setattr(
        "wardell.ollama_client.time.sleep",
        lambda delay: delays.append(delay)
    )

    client = OllamaClient(
        max_retries=2,
        retry_delay=1.0
    )

    with pytest.raises(ProviderTimeoutError):
        client.chat([])

    assert len(attempts) == 3
    assert delays == [1.0, 2.0]

def test_chat_retries_after_connection_error(monkeypatch):
    attempts = []
    delays = []

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "Connection restored!"
                }
            }

    def fake_post(*args, **kwargs):
        attempts.append(1)

        if len(attempts) == 1:
            raise requests.exceptions.ConnectionError()

        return FakeResponse()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    monkeypatch.setattr(
        "wardell.ollama_client.time.sleep",
        lambda delay: delays.append(delay)
    )

    client = OllamaClient(max_retries=2)

    answer = client.chat([])

    assert answer == ModelResponse(content="Connection restored!")
    assert len(attempts) == 2
    assert delays == [1.0]  

def test_chat_retries_after_server_error(monkeypatch):
    attempts = []
    delays = []

    class FakeResponse:
        def __init__(self, status_code):
            self.status_code = status_code

        def raise_for_status(self):
            if self.status_code >= 400:
                raise requests.exceptions.HTTPError(
                    "Server error",
                    response=self
                )

        def json(self):
            return {
                "message": {
                    "content": "Server recovered!"
                }
            }

    def fake_post(*args, **kwargs):
        attempts.append(1)

        if len(attempts) == 1:
            return FakeResponse(500)

        return FakeResponse(200)

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    monkeypatch.setattr(
        "wardell.ollama_client.time.sleep",
        lambda delay: delays.append(delay)
    )

    client = OllamaClient(max_retries=2)

    answer = client.chat([])

    assert answer == ModelResponse(content="Server recovered!")
    assert len(attempts) == 2
    assert delays == [1.0]

def test_chat_does_not_retry_client_error(monkeypatch):
    attempts = []

    class FakeResponse:
        status_code = 400

        def raise_for_status(self):
            raise requests.exceptions.HTTPError(
                "Bad request",
                response=self
            )

    def fake_post(*args, **kwargs):
        attempts.append(1)
        return FakeResponse()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    client = OllamaClient(max_retries=2)

    with pytest.raises(ProviderResponseError):
        client.chat([])

    assert len(attempts) == 1

def test_chat_raises_error_after_exhausting_retries(monkeypatch):
    attempts = []
    delays = []

    def fake_post(*args, **kwargs):
        attempts.append(1)
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    monkeypatch.setattr(
        "wardell.ollama_client.time.sleep",
        lambda delay: delays.append(delay)
    )

    client = OllamaClient(
        max_retries=2,
        retry_delay=1.0
    )

    with pytest.raises(ProviderTimeoutError):
        client.chat([])

    assert len(attempts) == 3
    assert delays == [1.0, 2.0]

def test_chat_sends_tool_definitions(monkeypatch):
    received = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "Ready."
                }
            }

    def fake_post(*args, **kwargs):
        received.update(kwargs)
        return FakeResponse()

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        fake_post
    )

    tool = ToolDefinition(
        name="calculator",
        description="Performs arithmetic calculations.",
        input_schema={
            "type": "object",
            "properties": {
                "expression": {"type": "string"}
            },
            "required": ["expression"]
        }
    )

    client = OllamaClient()
    client.chat([], tools=[tool])

    assert received["json"]["tools"] == [
        {
            "type": "function",
            "function": {
                "name": "calculator",
                "description": "Performs arithmetic calculations.",
                "parameters": tool.input_schema
            }
        }
    ]

def test_chat_parses_tool_calls(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "",
                    "tool_calls": [
                        {
                            "function": {
                                "name": "calculator",
                                "arguments": {
                                    "expression": "25 * 17"
                                }
                            }
                        }
                    ]
                }
            }

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        lambda *args, **kwargs: FakeResponse()
    )

    client = OllamaClient()
    response = client.chat([])

    assert response == ModelResponse(
        content=None,
        tool_calls=[
            ToolCall(
                name="calculator",
                arguments={"expression": "25 * 17"}
            )
        ]
    )

def test_chat_parses_normal_text_response(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "The answer is 425."
                }
            }

    monkeypatch.setattr(
        "wardell.ollama_client.requests.post",
        lambda *args, **kwargs: FakeResponse()
    )

    client = OllamaClient()
    response = client.chat([])

    assert response.content == "The answer is 425."
    assert response.tool_calls == []