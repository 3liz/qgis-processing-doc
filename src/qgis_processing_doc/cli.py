"""Command line interface for the QGIS processing documentation generator."""

from __future__ import annotations

from pathlib import Path

import click

from .extractor import build_documentation
from .loader import PluginLoadError, load_plugin_providers, registered_providers
from .qgis import qgis_application


@click.group()
@click.version_option(package_name="qgis-processing-doc")
def cli() -> None:
    """Generate documentation for QGIS processing providers."""


@cli.command()
@click.option(
    "-p",
    "--plugin",
    "plugin",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Path to a QGIS plugin package to load providers from.",
)
@click.option(
    "--provider",
    "providers",
    multiple=True,
    metavar="ID",
    help="Restrict extraction to providers with this id (repeatable).",
)
@click.option(
    "-o",
    "--output",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Write the JSON to this file instead of standard output.",
)
@click.option(
    "--indent",
    type=int,
    default=2,
    show_default=True,
    help="Indentation width of the generated JSON.",
)
def generate(
    plugin: Path | None,
    providers: tuple[str, ...],
    output: Path | None,
    indent: int,
) -> None:
    """Extract processing informations and generate the documentation JSON.

    Providers are taken either from a plugin source (``--plugin``) or from the
    providers already registered by QGIS (filtered with ``--provider``).
    """
    provider_ids = list(providers) or None

    try:
        with qgis_application():
            if plugin is not None:
                loaded = load_plugin_providers(plugin)
                if provider_ids is not None:
                    wanted = set(provider_ids)
                    loaded = [p for p in loaded if p.id() in wanted]
            else:
                loaded = registered_providers(provider_ids)

            documentation = build_documentation(loaded)
            payload = documentation.model_dump_json(indent=indent)
    except PluginLoadError as err:
        raise click.ClickException(str(err)) from err

    if output is not None:
        output.write_text(payload, encoding="utf-8")
        click.echo(f"Documentation written to {output}", err=True)
    else:
        click.echo(payload)


@cli.command("list")
@click.option(
    "-p",
    "--plugin",
    "plugin",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Path to a QGIS plugin package to load providers from.",
)
def list_providers(plugin: Path | None) -> None:
    """List available processing providers and their algorithm count."""
    try:
        with qgis_application():
            loaded = load_plugin_providers(plugin) if plugin is not None else registered_providers()
            for provider in loaded:
                click.echo(f"{provider.id()}\t{provider.longName()}\t{len(provider.algorithms())} algorithms")
    except PluginLoadError as err:
        raise click.ClickException(str(err)) from err


def main() -> None:
    """Entry point wrapper used by the console script."""
    cli(prog_name="qgis-processing-doc")


if __name__ == "__main__":
    main()
