from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest


def make_shell():
    from ramalama.chat import RamaLamaShell

    args = SimpleNamespace(prefix=">>> ", url="http://localhost:11434", mcp=None, rag=None, ARGS=[])
    provider = MagicMock()
    provider.build_url.return_value = "http://localhost:11434"
    shell = RamaLamaShell(args, provider=provider)
    return shell


def test_backslash_continuation_without_space():
    """Backslash alone (no leading space) should trigger line continuation."""
    shell = make_shell()

    result = shell.default("hello\\")
    assert result is False
    assert shell.content == ["hello"]


def test_backslash_continuation_with_space():
    """Backslash preceded by a space should also trigger line continuation."""
    shell = make_shell()

    result = shell.default("hello \\")
    assert result is False
    assert shell.content == ["hello"]


def test_backslash_continuation_collects_lines():
    """Multiple continuation lines should be joined before sending."""
    shell = make_shell()

    shell.default("hello\\")

    with patch.object(shell, "_req", return_value=None):
        shell.default("how are you?")

    assert shell.content == []
    # conversation_history should contain the joined message
    texts = [m.text for m in shell.conversation_history if hasattr(m, "text")]
    assert "hello\nhow are you?" in texts
