# opencode-local-llm

Auto-detect and configure local LLMs for [opencode](https://opencode.ai).

## Installation

```bash
pip install opencode-local-llm
```

Or install from source:

```bash
git clone https://github.com/praneel/opencode-local-llm.git
cd opencode-local-llm
pip install -e .
```

## Prerequisites

- [LM Studio](https://lmstudio.ai/) running with a model loaded
- [opencode](https://opencode.ai) installed

## Usage

### Detect running servers

```bash
opencode-local-llm detect
```

### List available models

```bash
opencode-local-llm list
```

### Add a model to opencode

```bash
# Interactive mode - shows available models
opencode-local-llm add

# Add specific model
opencode-local-llm add llama-3.1-8b-instruct
```

### Check configuration

```bash
opencode-local-llm status
```

### Remove a model

```bash
# Interactive mode
opencode-local-llm remove -i

# Remove specific model
opencode-local-llm remove llama-3.1-8b-instruct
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
opencode-local-llm test
```

## License

MIT
