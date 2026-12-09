import pytest

from wardell import config
from wardell.config import WardellConfig


def test_config_has_default_values():
    config = WardellConfig()

    assert config.model == "qwen3:4b"
    assert config.ollama_url == "http://localhost:11434"
    assert config.database_path == "wardell.db"


def test_config_accepts_custom_values():
    config = WardellConfig(
        model="llama3",
        ollama_url="http://localhost:1234",
        database_path="research.db"
    )

    assert config.model == "llama3"
    assert config.ollama_url == "http://localhost:1234"
    assert config.database_path == "research.db"


def test_config_rejects_empty_model():
    with pytest.raises(ValueError):
        WardellConfig(model="")


def test_config_rejects_invalid_url():
    with pytest.raises(ValueError):
        WardellConfig(ollama_url="localhost:11434")


def test_config_rejects_empty_database_path():
    with pytest.raises(ValueError):
        WardellConfig(database_path="")


def test_config_rejects_empty_system_instructions():
    with pytest.raises(ValueError):
        WardellConfig(system_instructions="")

def test_config_loads_environment_variables(monkeypatch):
    monkeypatch.setenv("WARDELL_MODEL", "llama3")
    monkeypatch.setenv(
        "WARDELL_OLLAMA_URL",
        "http://localhost:1234"
    )
    monkeypatch.setenv(
        "WARDELL_DATABASE_PATH",
        "research.db"
    )
    monkeypatch.setenv(
        "WARDELL_SYSTEM_INSTRUCTIONS",
        "You are a research assistant."
    )
    monkeypatch.setenv("WARDELL_TIMEOUT", "60")

    config = WardellConfig.from_environment()

    assert config.model == "llama3"
    assert config.ollama_url == "http://localhost:1234"
    assert config.database_path == "research.db"
    assert config.system_instructions == "You are a research assistant."
    assert config.system_prompt == (
        "You are Wardell.\n\nYou are a research assistant."
    )
    assert config.request_timeout == 60.0


def test_config_uses_defaults_when_environment_is_missing(monkeypatch):
    monkeypatch.delenv("WARDELL_MODEL", raising=False)
    monkeypatch.delenv("WARDELL_OLLAMA_URL", raising=False)
    monkeypatch.delenv("WARDELL_DATABASE_PATH", raising=False)
    monkeypatch.delenv("WARDELL_SYSTEM_PROMPT", raising=False)

    config = WardellConfig.from_environment()

    assert config.model == "qwen3:4b"
    assert config.database_path == "wardell.db"
    
def test_provider_defaults_to_ollama():
    config = WardellConfig()

    assert config.provider == "ollama"


def test_provider_can_be_loaded_from_environment(monkeypatch):
    monkeypatch.setenv("WARDELL_PROVIDER", "ollama")

    config = WardellConfig.from_environment()

    assert config.provider == "ollama"

def test_config_has_default_request_timeout():
    config = WardellConfig()

    assert config.request_timeout == 120.0


def test_config_accepts_custom_request_timeout():
    config = WardellConfig(request_timeout=45.0)

    assert config.request_timeout == 45.0


@pytest.mark.parametrize("timeout", [0, -1, float("inf"), float("nan")])
def test_config_rejects_invalid_request_timeout(timeout):
    with pytest.raises(ValueError):
        WardellConfig(request_timeout=timeout)


def test_config_loads_request_timeout_from_environment(monkeypatch):
    monkeypatch.setenv("WARDELL_TIMEOUT", "45")

    config = WardellConfig.from_environment()

    assert config.request_timeout == 45.0


def test_config_uses_default_request_timeout_when_environment_is_missing(monkeypatch):
    monkeypatch.delenv("WARDELL_TIMEOUT", raising=False)

    config = WardellConfig.from_environment()

    assert config.request_timeout == 120.0

def test_config_default_max_input_tokens():
    config = WardellConfig()

    assert config.max_input_tokens == 4096


def test_config_custom_max_input_tokens():
    config = WardellConfig(max_input_tokens=2048)

    assert config.max_input_tokens == 2048


def test_config_rejects_invalid_max_input_tokens():
    with pytest.raises(ValueError):
        WardellConfig(max_input_tokens=0)

    with pytest.raises(ValueError):
        WardellConfig(max_input_tokens=-100)

    with pytest.raises(ValueError):
        WardellConfig(max_input_tokens=1.5)

    with pytest.raises(ValueError):
        WardellConfig(max_input_tokens=True)


def test_config_reads_max_input_tokens_from_environment(monkeypatch):
    monkeypatch.setenv("WARDELL_MAX_INPUT_TOKENS", "2048")

    config = WardellConfig.from_environment()

    assert config.max_input_tokens == 2048

def test_config_builds_default_system_prompt():
    config = WardellConfig()

    assert config.system_prompt == (
        "You are Wardell.\n\n"
        "You are a helpful AI assistant. Answer clearly and accurately."
    )

def test_config_rejects_invalid_environment_timeout(monkeypatch):
    monkeypatch.setenv("WARDELL_TIMEOUT", "banana")

    with pytest.raises(
        ValueError,
        match="WARDELL_TIMEOUT must be a valid number."
    ):
        WardellConfig.from_environment()


def test_config_rejects_invalid_environment_token_limit(monkeypatch):
    monkeypatch.setenv("WARDELL_MAX_INPUT_TOKENS", "banana")

    with pytest.raises(
        ValueError,
        match="WARDELL_MAX_INPUT_TOKENS must be a valid integer."
    ):
        WardellConfig.from_environment()