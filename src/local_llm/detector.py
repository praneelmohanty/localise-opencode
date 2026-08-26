"""Auto-detect local LLM servers."""

from dataclasses import dataclass, field

import httpx


@dataclass
class LMStudioServer:
    """Represents a detected LM Studio server."""

    host: str
    port: int
    models: list[str] = field(default_factory=list)

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}/v1"


# Common LM Studio ports to scan
LM_STUDIO_PORTS = [1234, 8080, 5000]


def detect_lm_studio(
    host: str = "localhost",
    port: int = 1234,
    timeout: float = 2.0,
) -> LMStudioServer | None:
    """Detect a running LM Studio server on a specific port.

    Args:
        host: Host to scan.
        port: Port to scan.
        timeout: Connection timeout in seconds.

    Returns:
        LMStudioServer with models if detected, None otherwise.
    """
    base_url = f"http://{host}:{port}/v1"

    try:
        with httpx.Client(timeout=timeout) as client:
            response = client.get(f"{base_url}/models")
            response.raise_for_status()

            data = response.json()
            models = [
                m["id"] for m in data.get("data", [])
                if "embed" not in m["id"].lower()
            ]

            return LMStudioServer(host=host, port=port, models=models)

    except (httpx.HTTPError, httpx.ConnectError, KeyError, ValueError):
        return None


def scan_ports(
    host: str = "localhost",
    ports: list[int] | None = None,
    timeout: float = 2.0,
) -> list[LMStudioServer]:
    """Scan multiple ports for LM Studio servers.

    Args:
        host: Host to scan.
        ports: List of ports to scan. Defaults to common LM Studio ports.
        timeout: Connection timeout in seconds.

    Returns:
        List of detected servers.
    """
    if ports is None:
        ports = LM_STUDIO_PORTS

    servers = []
    for port in ports:
        server = detect_lm_studio(host, port, timeout)
        if server:
            servers.append(server)

    return servers


def get_models_from_server(
    host: str = "localhost",
    port: int = 1234,
    timeout: float = 5.0,
) -> list[str]:
    """Fetch available models from a specific server.

    Args:
        host: Server host.
        port: Server port.
        timeout: Request timeout in seconds.

    Returns:
        List of model IDs.
    """
    base_url = f"http://{host}:{port}/v1"

    try:
        with httpx.Client(timeout=timeout) as client:
            response = client.get(f"{base_url}/models")
            response.raise_for_status()

            data = response.json()
            return [m["id"] for m in data.get("data", [])]

    except (httpx.HTTPError, httpx.ConnectError, KeyError, ValueError):
        return []
