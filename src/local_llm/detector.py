from dataclasses import dataclass, field


@dataclass
class ServerInfo:
    provider_name: str
    host: str
    port: int
    models: list[str] = field(default_factory=list)

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}/v1"


LM_STUDIO_PORTS = [1234, 8080, 5000]
OLLAMA_PORTS = [11434]


def scan_all(host: str = "localhost", timeout: float = 2.0) -> list[ServerInfo]:
    from local_llm.providers import detect_all_providers

    servers = []
    for provider in detect_all_providers(host=host):
        try:
            models = provider.get_models(timeout=timeout)
            servers.append(ServerInfo(
                provider_name=provider.PROVIDER_NAME,
                host=provider.host,
                port=provider.port,
                models=[m.id for m in models],
            ))
        except Exception:
            pass
    return servers


def scan_provider(host: str, provider_name: str, timeout: float = 2.0) -> ServerInfo | None:
    from local_llm.providers import get_provider

    try:
        provider = get_provider(provider_name, host=host)
    except ValueError:
        return None

    if not provider.is_available(timeout=timeout):
        return None

    try:
        models = provider.get_models(timeout=timeout)
        return ServerInfo(
            provider_name=provider.PROVIDER_NAME,
            host=provider.host,
            port=provider.port,
            models=[m.id for m in models],
        )
    except Exception:
        return None


def detect_lm_studio(host: str = "localhost", port: int = 1234, timeout: float = 2.0):
    result = scan_provider(host, "lmstudio", timeout)
    if result and result.port == port:
        return result
    return None


def scan_ports(host: str = "localhost", ports: list[int] | None = None, timeout: float = 2.0):
    return scan_provider(host, "lmstudio", timeout)


def get_models_from_server(host: str = "localhost", port: int = 1234, timeout: float = 5.0):
    result = scan_provider(host, "lmstudio", timeout)
    if result:
        return result.models
    return []
