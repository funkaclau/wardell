from wardell.provider_errors import (
    ModelProviderError,
    ProviderConnectionError,
    ProviderTimeoutError,
    ProviderResponseError,
)


def test_provider_errors_inherit_from_base_error():
    assert issubclass(ProviderConnectionError, ModelProviderError)
    assert issubclass(ProviderTimeoutError, ModelProviderError)
    assert issubclass(ProviderResponseError, ModelProviderError)


def test_provider_errors_can_be_raised_and_caught():
    try:
        raise ProviderConnectionError("Ollama is unavailable.")
    except ModelProviderError as error:
        assert str(error) == "Ollama is unavailable."