# Show HN: NeuroCLI — Turn Plain English into Shell Commands Using Local LLMs

> "I got tired of remembering `find . -type f -name '*.pyc' -delete` when I could just say 'remove all python cache files'"

## What it does

NeuroCLI converts natural language into shell commands using a local LLM (Ollama, OpenAI, or Anthropic). It learns from your command history to improve suggestions over time.

```bash
$ neuro "compress all images in current folder"
$ find . -maxdepth 1 -type f \( -iname "*.jpg" -o -iname "*.png" -o -iname "*.gif" \) -exec tar -czvf images.tar.gz {} +

$ neuro "show me the largest directories in this project"
$ du -h --max-depth=1 . | sort -rh | head -10

$ neuro "kill all processes using more than 1GB of RAM"
$ ps aux --sort=-%mem | awk 'NR==1{next} $6 > 1024000 {print $2}' | xargs kill
```

## How it works

1. **Context builder** — captures cwd, directory contents, and git status
2. **History learner** — pulls recent successful commands to improve suggestions
3. **LLM call** — feeds everything to Ollama (local) or OpenAI/Anthropic (cloud)
4. **Safety checks** — detects destructive commands, prompts for confirmation

## Why I built it

I'm a robotics/AI developer who spends half my day in the terminal. Every time I needed a complex `find` or `ps` command, I'd have to Google it. Now I just type what I mean.

Uses **Ollama** by default so everything runs locally — no data leaves your machine.

## Quick start

```bash
pip install neurocli

# Install Ollama (one-time)
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.2

# Use it
neuro "find all files modified in the last 7 days"
neuro --dry-run "delete all .pyc files recursively"
```

## What's next

- Shell history embedding for smarter suggestions
- Team command library (shared snippets)
- Zsh/Fish auto-complete plugin

GitHub: https://github.com/AmSach/NeuroCLI
Install: `pip install neurocli`