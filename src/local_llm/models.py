from dataclasses import dataclass
from enum import Enum


class ProviderType(Enum):
    LM_STUDIO = "lmstudio"

@dataclass
class ServerInfo:
    provider: ProviderType
    host: str
    port: int
    models: list[str]

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}/v1"

@dataclass
class ConfigResult:
    success: bool
    message: str
    config_path: str | None = None
    model: str | None = None
