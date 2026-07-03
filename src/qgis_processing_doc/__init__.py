"""QGIS processing documentation generator.

The library modules (:mod:`~qgis_processing_doc.models`,
:mod:`~qgis_processing_doc.extractor`, :mod:`~qgis_processing_doc.loader`) can
be imported without pulling in the CLI dependencies; ``main`` is imported
lazily so that ``click`` is only required when the command line is used.
"""


def main() -> None:
    """Run the command line interface (lazy import of the CLI)."""
    from .cli import main as _main

    _main()


__all__ = ["main"]
