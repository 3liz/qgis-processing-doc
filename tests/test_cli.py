"""Tests for the command line interface wiring (no QGIS required)."""

from click.testing import CliRunner

from qgis_processing_doc.cli import cli


def test_cli_help():
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "generate" in result.output
    assert "list" in result.output


def test_generate_help():
    result = CliRunner().invoke(cli, ["generate", "--help"])
    assert result.exit_code == 0
    assert "--plugin" in result.output
    assert "--provider" in result.output
    assert "--output" in result.output
    assert "--markdown" in result.output
    assert "--template-dir" in result.output
