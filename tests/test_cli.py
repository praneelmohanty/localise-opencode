"""Tests for CLI module."""

from typer.testing import CliRunner

from local_llm.cli import app

runner = CliRunner()


def test_version_command():
    """Test version command outputs version."""
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "1.0.0" in result.output


def test_help():
    """Test help command shows usage."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Auto-detect and configure local LLMs" in result.output
