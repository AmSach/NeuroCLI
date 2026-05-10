"""NeuroCLI — AI Shell Copilot that converts natural language to shell commands."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

CONFIG_DIR = Path.home() / ".config" / "neurocli"
HISTORY_FILE = CONFIG_DIR / "history.jsonl"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_MODEL = "llama3.2"
PROVIDER = "ollama"


def ensure_config():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        default_config = {"provider": PROVIDER, "model": DEFAULT_MODEL, "unsafe_patterns": []}
        CONFIG_FILE.write_text(json.dumps(default_config, indent=2))
    return json.loads(CONFIG_FILE.read_text())


def get_context() -> str:
    """Build context from current environment."""
    ctx = []
    try:
        cwd = os.getcwd()
        ctx.append(f"Current directory: {cwd}")
        items = os.listdir(cwd)
        ctx.append(f"Contents: {', '.join(items[:20])}")
    except Exception:
        pass
    try:
        git_status = subprocess.run(
            ["git", "status", "--short"], capture_output=True, text=True, timeout=5
        )
        if git_status.stdout.strip():
            ctx.append(f"Git status:\n{git_status.stdout.strip()}")
    except Exception:
        pass
    return "\n".join(ctx)


def build_prompt(nl_input: str, context: str, history: list[str]) -> str:
    """Construct the prompt for the LLM."""
    history_section = ""
    if history:
        history_section = f"\nRecent command history:\n" + "\n".join(f"- {h}" for h in history[-5:])

    return f"""Convert this natural language request into a precise shell command.

Context:
{context}
{history_section}

Request: {nl_input}

Output ONLY the raw shell command, no markdown, no backticks, no explanation.
If the command is destructive (rm -rf, dd, mkfs, etc.) prefix it with [UNSAFE].
If the request cannot be safely converted to a shell command, output: # Cannot translate"""


def call_llm(prompt: str, config: dict) -> str:
    """Call the configured LLM provider."""
    provider = config.get("provider", PROVIDER)
    model = config.get("model", DEFAULT_MODEL)

    if provider == "ollama":
        import urllib.request
        import urllib.error

        req_data = {"model": model, "prompt": prompt, "stream": False}
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=json.dumps(req_data).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read())
                return result.get("response", "").strip()
        except (urllib.error.URLError, Exception) as e:
            return f"# Error: Ollama not running — {e}\n# Install: curl -fsSL https://ollama.com/install.sh | sh"
    elif provider == "openai":
        import urllib.request
        import urllib.error

        api_key = os.environ.get("OPENAI_API_KEY", "")
        if not api_key:
            return "# Error: OPENAI_API_KEY not set"
        req_data = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}],
        }
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(req_data).encode(),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read())
                return result["choices"][0]["message"]["content"].strip()
        except (urllib.error.UXLError, Exception) as e:
            return f"# Error: {e}"
    else:
        return f"# Unknown provider: {provider}"


def is_destructive(cmd: str) -> bool:
    """Check if command appears destructive."""
    unsafe = ["rm -rf", "dd if=", "mkfs", ":(){:|:&}:;", ">$", "chmod -R 777 /"]
    return any(u in cmd for u in unsafe)


def run_command(cmd: str) -> tuple[int, str, str]:
    """Execute a shell command, return (code, stdout, stderr)."""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120)
    return result.returncode, result.stdout, result.stderr


def save_history(nl_input: str, cmd: str, success: bool):
    """Save execution to history."""
    ensure_config()
    entry = {"nl": nl_input, "cmd": cmd, "success": success}
    with HISTORY_FILE.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def load_history() -> list[str]:
    """Load recent commands from history."""
    if not HISTORY_FILE.exists():
        return []
    cmds = []
    try:
        with HISTORY_FILE.open() as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    if entry.get("success"):
                        cmds.append(entry["cmd"])
                except json.JSONDecodeError:
                    pass
    except Exception:
        pass
    return cmds


def main():
    parser = argparse.ArgumentParser(description="NeuroCLI — AI Shell Copilot")
    parser.add_argument("prompt", nargs="*", help="Natural language command")
    parser.add_argument("--dry-run", action="store_true", help="Preview command without running")
    parser.add_argument("--unsafe", action="store_true", help="Skip confirmation for unsafe commands")
    parser.add_argument("--configure", action="store_true", help="Open configuration")
    parser.add_argument("--model", help="Override model")
    args = parser.parse_args()

    if args.configure:
        ensure_config()
        print(f"Config: {CONFIG_FILE}")
        print(CONFIG_FILE.read_text())
        return

    if not args.prompt:
        parser.print_help()
        return

    nl_input = " ".join(args.prompt)
    config = ensure_config()
    if args.model:
        config["model"] = args.model

    context = get_context()
    history = load_history()
    prompt = build_prompt(nl_input, context, history)

    raw = call_llm(prompt, config)

    lines = raw.strip().split("\n")
    cmd = lines[0].strip()

    if cmd.startswith("# Cannot translate") or cmd.startswith("# Error"):
        print(cmd)
        return

    destructive = is_destructive(cmd)

    if not args.unsafe and destructive:
        print(f"\n⚠️  DESTRUCTIVE COMMAND DETECTED")
        print(f"Command: {cmd}")
        confirm = input("Run anyway? [y/N]: ").strip().lower()
        if confirm != "y":
            print("Aborted.")
            return

    if args.dry_run or destructive and not args.unsafe:
        print(f"\n{'[DRY-RUN] ' if args.dry_run else ''}{cmd}")
        return

    print(f"\n$ {cmd}")
    code, stdout, stderr = run_command(cmd)
    if stdout:
        print(stdout)
    if stderr:
        print(stderr, file=sys.stderr)

    success = code == 0
    save_history(nl_input, cmd, success)

    sys.exit(code)


if __name__ == "__main__":
    main()