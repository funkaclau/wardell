class ModelProviderError(Exception):
    """Base exception for model provider errors."""


class ProviderConnectionError(ModelProviderError):
    """Raised when a provider cannot be reached."""


class ProviderTimeoutError(ModelProviderError):
    """Raised when a provider request times out."""


class ProviderResponseError(ModelProviderError):
    """Raised when a provider returns an invalid response."""