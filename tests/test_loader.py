"""Tests for the plugin loader helpers that do not require QGIS."""

import pytest

from qgis_processing_doc.loader import PluginLoadError, _import_plugin, _MockInterface


def test_mock_interface_returns_noop_callables():
    iface = _MockInterface()
    # Any attribute access yields a callable that swallows its arguments.
    assert iface.addPluginToMenu("menu", "action") is None
    assert "addPluginToMenu" in iface._calls


def test_import_plugin_rejects_non_package(tmp_path):
    with pytest.raises(PluginLoadError, match="not a QGIS plugin package"):
        _import_plugin(tmp_path)


def test_import_plugin_reports_import_error(tmp_path):
    plugin_dir = tmp_path / "broken_plugin"
    plugin_dir.mkdir()
    (plugin_dir / "__init__.py").write_text("import a_module_that_does_not_exist\n")

    with pytest.raises(PluginLoadError, match="Cannot import plugin"):
        _import_plugin(plugin_dir)
