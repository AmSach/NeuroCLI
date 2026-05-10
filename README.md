# NeuroCLI — AI Shell Copilot

**NeuroCLI** transforms natural language into shell commands using a local LLM. It learns from your command history to improve suggestions over time.

## Features

- **Natural language to shell**: Type `neuro "compress all images in current folder"` → gets `find . -maxdepth 1 -type f \( -iname "*.jpg" -o -iname "*.png" -o -iname "*.gif" \) -exec tar -czvf images.tar.gz {} +`
- **History learning**: Saves executed commands and uses them to fine-tune suggestions
- **Safety mode**: Shows command before execution, requires confirmation for destructive ops
- **Dry run**: Preview any command without running it
- **Context awareness**: Uses current directory, git status, and environment to build context

## Installation

```bash
pip install neurocli
# or
pipx install neurocli
```

## Quick Start

```bash
neuro "find all python files modified in the last 7 days"
neuro --dry-run "delete all .pyc files recursively"
neuro --unsafe "kill all node processes"
```

## Configuration

```bash
neuro --configure  # Set LLM provider (ollama, openai, anthropic)
```

## Requirements

- Python 3.10+
- LLM provider (Ollama recommended for local, or OpenAI/Anthropic API key)

## License

MIT