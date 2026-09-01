# localise-opencode

Auto-detect and configure local LLMs for [opencode](https://opencode.ai).

**Version:** 1.0.0

## Installation

```bash
pip install localise-opencode
```

Or install from source:

```bash
git clone https://github.com/praneel/localise-opencode.git
cd localise-opencode
pip install -e .
```

## Prerequisites

- [LM Studio](https://lmstudio.ai/) running with a model loaded
- [opencode](https://opencode.ai) installed

## Usage

### Detect running servers

```bash
localise-opencode detect
```

### List available models

```bash
localise-opencode list
```

### Add a model to opencode

```bash
# Interactive mode - shows available models
localise-opencode add

# Add specific model
localise-opencode add llama-3.1-8b-instruct

# Add all models from a provider
localise-opencode add all
```

### Check configuration

```bash
localise-opencode status
```

### Remove a model

```bash
# Interactive mode
localise-opencode remove -i

# Remove specific model
localise-opencode remove llama-3.1-8b-instruct

# Remove specific provider/all models
localise-opencode remove lmstudio
```

## Configuration

The tool modifies `~/.config/opencode/opencode.jsonc` to add your local LLM provider.

Example configuration added:

```jsonc
{
  "provider": {
    "lmstudio": {
      "name": "LM Studio",
      "base_url": "http://localhost:1234/v1",
      "api_key": "lm-studio",
      "models": {
        "llama-3.1-8b-instruct": {}
      }
    }
  }
}
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run linter
ruff check src/

# Run tests
localise-opencode test
```

## License

MIT