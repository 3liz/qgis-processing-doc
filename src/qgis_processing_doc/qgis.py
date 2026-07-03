"""Headless QGIS application life cycle management.

The tool needs a running :class:`QgsApplication` in order to access the
processing registry. This module provides a context manager that boots QGIS
without a GUI and, optionally, initializes the processing framework so that
the native providers (``native``, ``gdal``, ...) become available.
"""

from __future__ import annotations

import os
import sys

from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Iterator

if TYPE_CHECKING:
    from qgis.core import QgsApplication

# Default location of the QGIS bundled python plugins (holds the ``processing``
# framework package). It is added to ``sys.path`` when processing is requested.
_DEFAULT_PLUGIN_PATHS = (
    "/usr/share/qgis/python/plugins",
    "/usr/local/share/qgis/python/plugins",
)


def _find_processing_path() -> str | None:
    """Return the first existing QGIS bundled plugins path, if any."""
    for candidate in _DEFAULT_PLUGIN_PATHS:
        if (Path(candidate) / "processing").is_dir():
            return candidate
    return None


@contextmanager
def qgis_application(*, init_processing: bool = True) -> Iterator[QgsApplication]:
    """Boot a headless QGIS application for the duration of the context.

    :param init_processing: When ``True`` the QGIS processing framework is
        initialized so that the built-in providers are registered.
    """
    from qgis.core import QgsApplication

    os.environ["QT_QPA_PLATFORM"] = "offscreen"

    app = QgsApplication([], False)
    app.initQgis()
    try:
        if init_processing:
            _init_processing()
        yield app
    finally:
        app.exitQgis()


def _init_processing() -> None:
    """Initialize the QGIS processing framework.

    The ``processing`` package ships with QGIS but is not importable by
    default; its location is added to ``sys.path`` on a best effort basis.
    """
    plugin_path = _find_processing_path()
    if plugin_path and plugin_path not in sys.path:
        sys.path.append(plugin_path)

    from processing.core.Processing import Processing

    Processing.initialize()
