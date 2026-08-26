# opencode-local-llm

Auto-detect and configure local LLMs for [opencode](https://opencode.ai).

## Features

- Auto-detect running LM Studio servers
- List available models from local LLM servers
- Add models to opencode config with a single command
- Interactive mode for easy model selection

## Installation

```bash
pip install opencode-local-llm
```

## Usage

```bash
# Detect running LM Studio servers
opencode-local-llm detect

# List available models
opencode-local-llm list

# Add a model (interactive)
opencode-local-llm add -i

# Add a specific model
opencode-local-llm add llama-3.2-3b

# Show current configuration
opencode-local-llm status
```

## Supported Providers

- **LM Studio** - Uses OpenAI-compatible API (default port: 1234)

## Development

```bash
# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Run linter
ruff check src/
```

## License

MIT
