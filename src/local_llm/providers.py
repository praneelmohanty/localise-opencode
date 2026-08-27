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
            owned_by=data.get("owned_by")
        )

class LMStudioProvider:
    PROVIDER_NAME = "lmstudio"
    DEFAULT_PORT = 1234

    def __init__(self, host: str = "localhost", port: int = DEFAULT_PORT):
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}/v1"

    def get_models(self, timeout: float = 5.0):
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

    def is_available(self, timeout: float = 2.0):
        try:
            with httpx.Client(timeout=timeout) as client:
                response = client.get(f"{self.base_url}/models")
                return response.status_code == 200
        except (httpx.HTTPError, httpx.ConnectError):
            return False

    def get_provider_config(self):
        return {
            "name": "LM Studio",
            "base_url": self.base_url,
            "api_key": "lm-studio"
        }

    def format_model_id(self, model_id: str):
        return f"{self.PROVIDER_NAME}/{model_id}"
