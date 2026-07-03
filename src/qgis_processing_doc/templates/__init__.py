"""Bundled Jinja templates.

The documentation JSON produced by the tool is meant to feed Jinja templates.
This package is the location for the default templates shipped with the tool.

The templates render Markdown, so the environment is configured for tidy
Markdown output (``trim_blocks``/``lstrip_blocks``) rather than HTML escaping.

Available templates:

``index.md.j2``
    Top level index listing every provider (context: ``documentation``).
``provider.md.j2``
    One page per provider, algorithms grouped by group (context: ``provider``).
``algorithm.md.j2``
    Standalone page for a single algorithm (context: ``algorithm``).
``macros.md.j2``
    Reusable Markdown macros imported by the templates above.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from jinja2 import Environment, PackageLoader, select_autoescape

if TYPE_CHECKING:
    from jinja2 import BaseLoader

TEMPLATES_PACKAGE = "qgis_processing_doc.templates"


def make_environment(loader: BaseLoader | None = None) -> Environment:
    """Return a Jinja :class:`~jinja2.Environment` for the documentation templates.

    ``loader`` defaults to a loader for the templates shipped with this package;
    pass a custom loader (e.g. a :class:`~jinja2.FileSystemLoader`) to render
    from a different template set. The environment is tuned for Markdown output:
    block tags do not leave stray blank lines and HTML autoescaping is disabled.
    """
    return Environment(
        loader=loader if loader is not None else PackageLoader(TEMPLATES_PACKAGE, "."),
        autoescape=select_autoescape(enabled_extensions=(), default=False),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
