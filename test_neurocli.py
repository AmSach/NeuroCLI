"""Tests for NeuroCLI."""
import pytest
from neurocli import is_destructive, build_prompt


def test_is_destructive():
    assert is_destructive("rm -rf /")
    assert is_destructive("dd if=/dev/zero of=/dev/sda")
    assert not is_destructive("find . -name '*.py'")
    assert not is_destructive("ls -la")


def test_build_prompt():
    prompt = build_prompt("list all python files", "Current directory: /home", [])
    assert "list all python files" in prompt
    assert "Current directory: /home" in prompt


def test_build_prompt_with_history():
    prompt = build_prompt("delete temp files", "/home", ["rm -rf /tmp/test"])
    assert "Recent command history" in prompt