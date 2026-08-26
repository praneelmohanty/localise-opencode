"""opencode configuration reader and writer."""

import json
from pathlib import Path
from typing import Any

# Default opencode config locations
OPENCODE_CONFIG_DIRS = [
    Path.home() / ".config" / "opencode",
    Path.home() / ".opencode",
]

OPENCODE_CONFIG_FILES = [
    "opencode.json",
    "opencode.jsonc",
]


def find_config(project_dir: Path | None = None) -> Path | None:
    """Find opencode.json config file.

    Checks project directory first, then global config locations.

    Args:
        project_dir: Project directory to check first.

    Returns:
        Path to config file if found, None otherwise.
    """
    # Check project directory
    if project_dir:
        for config_file in OPENCODE_CONFIG_FILES:
            config_path = project_dir / config_file
            if config_path.exists():
                return config_path

        # Check .opencode subdirectory
        for config_file in OPENCODE_CONFIG_FILES:
            config_path = project_dir / ".opencode" / config_file
            if config_path.exists():
                return config_path

    # Check global config locations
    for config_dir in OPENCODE_CONFIG_DIRS:
        for config_file in OPENCODE_CONFIG_FILES:
            config_path = config_dir / config_file
            if config_path.exists():
                return config_path

    return None


def read_config(config_path: Path) -> dict[str, Any]:
    """Read opencode config file (supports JSON and JSONC).

    Args:
        config_path: Path to config file.

    Returns:
        Config dictionary.

    Raises:
        FileNotFoundError: If config file doesn't exist.
        json.JSONDecodeError: If config file is invalid JSON.
    """
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path) as f:
        content = f.read()

    # Handle JSONC (JSON with comments and trailing commas)
    # Process character by character to handle strings properly
    result = []
    i = 0
    in_string = False
    escape_next = False

    while i < len(content):
        char = content[i]

        if escape_next:
            result.append(char)
            escape_next = False
            i += 1
            continue

        if char == '\\' and in_string:
            result.append(char)
            escape_next = True
            i += 1
            continue

        if char == '"':
            in_string = not in_string
            result.append(char)
            i += 1
            continue

        if not in_string:
            # Check for single-line comment
            if char == '/' and i + 1 < len(content) and content[i + 1] == '/':
                # Skip until end of line
                while i < len(content) and content[i] != '\n':
                    i += 1
                continue

        result.append(char)
        i += 1

    content = ''.join(result)

    # Remove trailing commas before } or ]
    import re
    content = re.sub(r',\s*([}\]])', r'\1', content)

    return json.loads(content)


def write_config(config_path: Path, config: dict[str, Any]) -> None:
    """Write opencode config file.

    Args:
        config_path: Path to config file.
        config: Config dictionary to write.
    """
    # Ensure parent directory exists
    config_path.parent.mkdir(parents=True, exist_ok=True)

    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")


def add_provider(
    config: dict[str, Any],
    provider_name: str,
    provider_config: dict[str, Any],
) -> dict[str, Any]:
    """Add or update a provider in opencode config.

    Merges with existing provider config if present.

    Args:
        config: Existing config dictionary.
        provider_name: Name of the provider (e.g., 'lmstudio').
        provider_config: Provider configuration to add.

    Returns:
        Updated config dictionary.
    """
    if "provider" not in config:
        config["provider"] = {}

    if provider_name in config["provider"]:
        # Merge with existing provider config
        existing = config["provider"][provider_name]
        existing.update(provider_config)
    else:
        config["provider"][provider_name] = provider_config

    return config


def add_model_to_provider(
    config: dict[str, Any],
    provider_name: str,
    model_id: str,
    model_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Add a model to a provider in opencode config.

    Args:
        config: Existing config dictionary.
        provider_name: Name of the provider (e.g., 'lmstudio').
        model_id: Model ID to add (e.g., 'llama-3.1-8b-instruct').
        model_config: Optional model-specific config. Defaults to empty dict.

    Returns:
        Updated config dictionary.
    """
    if "provider" not in config:
        config["provider"] = {}

    if provider_name not in config["provider"]:
        config["provider"][provider_name] = {}

    if "models" not in config["provider"][provider_name]:
        config["provider"][provider_name]["models"] = {}

    if model_config is None:
        model_config = {}

    config["provider"][provider_name]["models"][model_id] = model_config
    return config


def model_exists(config: dict[str, Any], provider_name: str, model_id: str) -> bool:
    """Check if a model already exists in the config.

    Args:
        config: Config dictionary.
        provider_name: Name of the provider.
        model_id: Model ID to check.

    Returns:
        True if model exists, False otherwise.
    """
    providers = config.get("provider", {})
    provider = providers.get(provider_name, {})
    models = provider.get("models", {})
    return model_id in models


def list_configured_models(config: dict[str, Any]) -> list[dict[str, str]]:
    """List all models configured in opencode config.

    Args:
        config: Config dictionary.

    Returns:
        List of dicts with 'provider' and 'model' keys.
    """
    result = []
    providers = config.get("provider", {})

    for provider_name, provider_config in providers.items():
        models = provider_config.get("models", {})
        for model_id in models:
            result.append({
                "provider": provider_name,
                "model": model_id,
            })

    return result


def remove_model_from_provider(
    config: dict[str, Any],
    provider_name: str,
    model_id: str,
) -> dict[str, Any]:
    """Remove a specific model from a provider.

    If it was the last model, removes the entire provider.

    Args:
        config: Config dictionary.
        provider_name: Name of the provider.
        model_id: Model ID to remove.

    Returns:
        Updated config dictionary.
    """
    providers = config.get("provider", {})
    provider = providers.get(provider_name, {})
    models = provider.get("models", {})

    if model_id in models:
        del models[model_id]

    # If no models left, remove the entire provider
    if not models:
        if provider_name in providers:
            del providers[provider_name]

        # Clear model if it was pointing to removed provider
        current_model = config.get("model", "")
        if current_model.startswith(f"{provider_name}/"):
            config.pop("model", None)
    else:
        config["provider"][provider_name]["models"] = models

    return config


def remove_provider(config: dict[str, Any], provider_name: str) -> dict[str, Any]:
    """Remove an entire provider from config.

    Args:
        config: Config dictionary.
        provider_name: Name of the provider to remove.

    Returns:
        Updated config dictionary.
    """
    providers = config.get("provider", {})

    if provider_name in providers:
        del providers[provider_name]

    # Clear model if it was pointing to removed provider
    current_model = config.get("model", "")
    if current_model.startswith(f"{provider_name}/"):
        config.pop("model", None)

    return config


def set_model(config: dict[str, Any], model: str) -> dict[str, Any]:
    """Set the default model in opencode config.

    Args:
        config: Existing config dictionary.
        model: Model string (e.g., 'lmstudio/llama-3.2-3b').

    Returns:
        Updated config dictionary.
    """
    config["model"] = model
    return config
