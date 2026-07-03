"""Loading of processing providers from a QGIS plugin source.

A QGIS plugin is a directory holding a python package whose ``__init__.py``
exposes a ``classFactory(iface)`` entry point. Processing providers are
registered by the plugin either from an ``initProcessing`` method or from
``initGui``. This module loads such a plugin without a running GUI and returns
the providers it registered into the processing registry.
"""

from __future__ import annotations

import importlib
import sys

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from types import ModuleType

    from qgis.core import QgsProcessingProvider


class PluginLoadError(RuntimeError):
    """Raised when a plugin source cannot be loaded."""


@dataclass
class _MockInterface:
    """Minimal stand-in for the QGIS interface used by ``classFactory``.

    Processing-only plugins accept an ``iface`` but do not rely on it outside
    of the GUI initialization; unknown attribute accesses return no-op
    callables so a plugin can be instantiated headless.
    """

    _calls: list[str] = field(default_factory=list)

    def __getattr__(self, name: str) -> Any:
        def _noop(*args: Any, **kwargs: Any) -> None:
            self._calls.append(name)

        return _noop


def _import_plugin(source: Path) -> ModuleType:
    """Import the plugin package located at ``source``.

    The parent directory is added to ``sys.path`` and the package is imported
    by its directory name.
    """
    source = source.resolve()
    if not (source / "__init__.py").is_file():
        raise PluginLoadError(f"'{source}' is not a QGIS plugin package (no __init__.py)")

    parent = str(source.parent)
    if parent not in sys.path:
        sys.path.insert(0, parent)

    try:
        return importlib.import_module(source.name)
    except ImportError as err:
        raise PluginLoadError(f"Cannot import plugin '{source.name}': {err}") from err


def _instantiate_plugin(module: ModuleType) -> Any:
    """Instantiate a plugin object from its ``classFactory`` entry point."""
    factory = getattr(module, "classFactory", None)
    if factory is None:
        raise PluginLoadError(f"Plugin '{module.__name__}' has no 'classFactory' entry point")
    return factory(_MockInterface())


def _register_provider(plugin: Any) -> None:
    """Trigger provider registration on a plugin object.

    ``initProcessing`` is preferred as it does not require the GUI; ``initGui``
    is used as a fallback and its GUI related failures are ignored once the
    provider has been registered.
    """
    if hasattr(plugin, "initProcessing"):
        plugin.initProcessing()
        return
    if hasattr(plugin, "initGui"):
        plugin.initGui()
        return
    raise PluginLoadError(
        "Plugin object exposes neither 'initProcessing' nor 'initGui'; "
        "cannot register its processing provider",
    )


def _processing_registry() -> Any:
    """Return the running QGIS processing registry.

    Raises :class:`PluginLoadError` if no QGIS application is initialized.
    """
    from qgis.core import QgsApplication

    registry = QgsApplication.processingRegistry()
    if registry is None:
        raise PluginLoadError("No QGIS processing registry available; is QGIS initialized?")
    return registry


def load_plugin_providers(source: str | Path) -> list[QgsProcessingProvider]:
    """Load a QGIS plugin and return the providers it registers.

    The processing registry is diffed around the plugin initialization so that
    only the providers added by this plugin are returned.

    :param source: Path to the plugin package directory.
    """
    registry = _processing_registry()
    before = {p.id() for p in registry.providers()}

    module = _import_plugin(Path(source))
    plugin = _instantiate_plugin(module)
    _register_provider(plugin)

    added = [p for p in registry.providers() if p.id() not in before]
    if not added:
        raise PluginLoadError(
            f"Plugin '{module.__name__}' did not register any processing provider",
        )
    return added


def registered_providers(ids: list[str] | None = None) -> list[QgsProcessingProvider]:
    """Return processing providers already registered in the registry.

    :param ids: When given, only the providers whose id is in this list are
        returned, in the requested order; unknown ids are reported.
    """
    registry = _processing_registry()
    if ids is None:
        return list(registry.providers())

    providers = []
    for provider_id in ids:
        provider = registry.providerById(provider_id)
        if provider is None:
            raise PluginLoadError(f"No registered provider with id '{provider_id}'")
        providers.append(provider)
    return providers
