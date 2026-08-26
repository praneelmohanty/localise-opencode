"""Shared data models."""

from dataclasses import dataclass
from enum import Enum


class ProviderType(Enum):
    """Supported LLM provider types."""

    LM_STUDIO = "lmstudio"


@dataclass
class ServerInfo:
    """Information about a detected LLM server."""

    provider: ProviderType
    host: str
    port: int
    models: list[str]

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}/v1"


@dataclass
class ConfigResult:
    """Result of a configuration operation."""

    success: bool
    message: str
    config_path: str | None = None
    model: str | None = None
