"""Provider-specific configurations for local LLMs."""

from dataclasses import dataclass
from typing import Any

import httpx


@dataclass
class ModelInfo:
    """Information about an available model."""

    id: str
    name: str | None = None
    owned_by: str | None = None

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> "ModelInfo":
        """Create ModelInfo from API response."""
        return cls(
            id=data.get("id", ""),
            name=data.get("name"),
            owned_by=data.get("owned_by"),
        )


class LMStudioProvider:
    """LM Studio provider using OpenAI-compatible API."""

    PROVIDER_NAME = "lmstudio"
    DEFAULT_PORT = 1234

    def __init__(self, host: str = "localhost", port: int = DEFAULT_PORT):
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}/v1"

    def get_models(self, timeout: float = 5.0) -> list[ModelInfo]:
        """Fetch available models from LM Studio.

        Args:
            timeout: Request timeout in seconds.

        Returns:
            List of available LLM models (excludes embedding models).

        Raises:
            httpx.HTTPError: If request fails.
        """
        with httpx.Client(timeout=timeout) as client:
            response = client.get(f"{self.base_url}/models")
            response.raise_for_status()
            data = response.json()

        models = []
        for model_data in data.get("data", []):
            model_id = model_data.get("id", "")
            # Skip embedding models
            if "embed" in model_id.lower():
                continue
            models.append(ModelInfo.from_api(model_data))

        return models

    def is_available(self, timeout: float = 2.0) -> bool:
        """Check if LM Studio server is available.

        Args:
            timeout: Request timeout in seconds.

        Returns:
            True if server is available, False otherwise.
        """
        try:
            with httpx.Client(timeout=timeout) as client:
                response = client.get(f"{self.base_url}/models")
                return response.status_code == 200
        except (httpx.HTTPError, httpx.ConnectError):
            return False

    def get_provider_config(self) -> dict[str, Any]:
        """Get provider configuration for opencode.json.

        Returns:
            Provider configuration dictionary.
        """
        return {
            "name": "LM Studio",
            "base_url": self.base_url,
            "api_key": "lm-studio",  # Dummy key, not required by LM Studio
        }

    def format_model_id(self, model_id: str) -> str:
        """Format model ID for opencode config.

        Args:
            model_id: Raw model ID from LM Studio.

        Returns:
            Formatted model ID with provider prefix.
        """
        return f"{self.PROVIDER_NAME}/{model_id}"
