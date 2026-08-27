from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import httpx


@dataclass
class ModelInfo:
    id: str
    name: str | None = None
    owned_by: str | None = None

    @classmethod
    def from_api(cls, data: dict[str, Any]):
        return cls(
            id=data.get("id", ""),
            name=data.get("name"),
            owned_by=data.get("owned_by"),
        )


class Provider(ABC):
    """Base class for all LLM providers."""

    PROVIDER_NAME: str
    DEFAULT_PORT: int

    def __init__(self, host: str = "localhost", port: int | None = None):
        self.host = host
        self.port = port or self.DEFAULT_PORT

    @abstractmethod
    def get_models(self, timeout: float = 5.0) -> list[ModelInfo]:
        pass

    @abstractmethod
    def is_available(self, timeout: float = 2.0) -> bool:
        pass

    @abstractmethod
    def get_provider_config(self) -> dict[str, Any]:
        pass

    @abstractmethod
    def format_model_id(self, model_id: str) -> str:
        pass


class LMStudioProvider(Provider):
    PROVIDER_NAME = "lmstudio"
    DEFAULT_PORT = 1234

    def __init__(self, host: str = "localhost", port: int | None = None):
        super().__init__(host, port)
        self.base_url = f"http://{self.host}:{self.port}/v1"

    def get_models(self, timeout: float = 5.0) -> list[ModelInfo]:
        with httpx.Client(timeout=timeout) as client:
            response = client.get(f"{self.base_url}/models")
            response.raise_for_status()
            data = response.json()

        models = []
        for model_data in data.get("data", []):
            model_id = model_data.get("id", "")
            if "embed" in model_id.lower():
                continue
            models.append(ModelInfo.from_api(model_data))
        return models

    def is_available(self, timeout: float = 2.0) -> bool:
        try:
            with httpx.Client(timeout=timeout) as client:
                response = client.get(f"{self.base_url}/models")
                return response.status_code == 200
        except (httpx.HTTPError, httpx.ConnectError):
            return False

    def get_provider_config(self) -> dict[str, Any]:
        return {
            "name": "LM Studio",
            "base_url": self.base_url,
            "api_key": "lm-studio",
        }

    def format_model_id(self, model_id: str) -> str:
        return f"{self.PROVIDER_NAME}/{model_id}"


class OllamaProvider(Provider):
    PROVIDER_NAME = "ollama"
    DEFAULT_PORT = 11434

    def __init__(self, host: str = "localhost", port: int | None = None):
        super().__init__(host, port)
        self.base_url = f"http://{self.host}:{self.port}"

    def get_models(self, timeout: float = 5.0) -> list[ModelInfo]:
        with httpx.Client(timeout=timeout) as client:
            response = client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            data = response.json()

        models = []
        for model_data in data.get("models", []):
            model_id = model_data.get("name", "")
            if "embed" in model_id.lower():
                continue
            models.append(ModelInfo(
                id=model_id,
                name=model_data.get("name"),
            ))
        return models

    def is_available(self, timeout: float = 2.0) -> bool:
        try:
            with httpx.Client(timeout=timeout) as client:
                response = client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except (httpx.HTTPError, httpx.ConnectError):
            return False

    def get_provider_config(self) -> dict[str, Any]:
        return {
            "name": "Ollama",
            "base_url": f"{self.base_url}/v1",
            "api_key": "ollama",
        }

    def format_model_id(self, model_id: str) -> str:
        return f"{self.PROVIDER_NAME}/{model_id}"


PROVIDERS: dict[str, type[Provider]] = {
    "lmstudio": LMStudioProvider,
    "ollama": OllamaProvider,
}


def get_provider(name: str, **kwargs) -> Provider:
    provider_class = PROVIDERS.get(name)
    if not provider_class:
        raise ValueError(f"Unknown provider: {name}. Available: {', '.join(PROVIDERS.keys())}")
    return provider_class(**kwargs)


def detect_all_providers(host: str = "localhost") -> list[Provider]:
    running = []
    for name, cls in PROVIDERS.items():
        provider = cls(host=host)
        if provider.is_available():
            running.append(provider)
    return running
