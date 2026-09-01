import json
from pathlib import Path
from typing import Any

OPENCODE_CONFIG_DIRS = [
    Path.home() / ".config" / "opencode",
    Path.home() / ".opencode",
]
OPENCODE_CONFIG_FILES = [
    "opencode.json",
    "opencode.jsonc",
]

def find_config(project_dir: Path | None = None):
    if project_dir:
        for config_file in OPENCODE_CONFIG_FILES:
            config_path = project_dir / config_file
            if config_path.exists():
                return config_path
        for config_file in OPENCODE_CONFIG_FILES:
            config_path = project_dir / ".opencode" / config_file
            if config_path.exists():
                return config_path

    for config_dir in OPENCODE_CONFIG_DIRS:
        for config_file in OPENCODE_CONFIG_FILES:
            config_path = config_dir / config_file
            if config_path.exists():
                return config_path
    return None

def read_config(config_path: Path):
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path) as f:
        content = f.read()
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
            if char == '/' and i + 1 < len(content) and content[i + 1] == '/':
                while i < len(content) and content[i] != '\n':
                    i += 1
                continue
        result.append(char)
        i += 1
    content = ''.join(result)

    import re
    content = re.sub(r',\s*([}\]])', r'\1', content)
    return json.loads(content)

def write_config(config_path: Path, config: dict[str, Any]):
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")

def add_provider(config: dict[str, Any], provider_name: str, provider_config: dict[str, Any]):
    if "provider" not in config:
        config["provider"] = {}

    if provider_name in config["provider"]:
        existing = config["provider"][provider_name]
        existing.update(provider_config)
    else:
        config["provider"][provider_name] = provider_config
    return config

def add_model_to_provider(config: dict[str, Any], provider_name: str, model_id: str, model_config: dict[str, Any] | None = None):
    if "provider" not in config:
        config["provider"] = {}

    if provider_name not in config["provider"]:
        config["provider"][provider_name] = {}

    if "models" not in config["provider"][provider_name]:
        config["provider"][provider_name]["models"] = {}

    if model_config is None:
        model_config = {}

    config["provider"][provider_name]["models"][model_id] = model_config

    whitelist = config["provider"][provider_name].get("whitelist", [])
    if model_id not in whitelist:
        whitelist.append(model_id)
    config["provider"][provider_name]["whitelist"] = whitelist

    return config

def model_exists(config: dict[str, Any], provider_name: str, model_id: str):
    providers = config.get("provider", {})
    provider = providers.get(provider_name, {})
    models = provider.get("models", {})
    return model_id in models

def list_configured_models(config: dict[str, Any]):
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

def remove_model_from_provider(config: dict[str, Any], provider_name: str, model_id: str):
    providers = config.get("provider", {})
    provider = providers.get(provider_name, {})
    models = provider.get("models", {})

    if model_id in models:
        del models[model_id]

    whitelist = config["provider"][provider_name].get("whitelist", [])
    if model_id in whitelist:
        whitelist.remove(model_id)
    config["provider"][provider_name]["whitelist"] = whitelist

    if not models:
        if provider_name in providers:
            del providers[provider_name]

        current_model = config.get("model", "")
        if current_model.startswith(f"{provider_name}/"):
            config.pop("model", None)
    else:
        config["provider"][provider_name]["models"] = models
    return config

def remove_provider(config: dict[str, Any], provider_name: str):
    providers = config.get("provider", {})
    if provider_name in providers:
        del providers[provider_name]

    current_model = config.get("model", "")
    if current_model.startswith(f"{provider_name}/"):
        config.pop("model", None)
    return config

def set_model(config: dict[str, Any], model: str):
    config["model"] = model
    return config
