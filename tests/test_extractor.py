"""Extraction tests against the built-in ``native`` QGIS provider.

These require a QGIS environment and are driven through the ``processing``
fixture defined in ``conftest.py``.
"""

from qgis_processing_doc.extractor import build_documentation, extract_algorithm
from qgis_processing_doc.loader import PluginLoadError, registered_providers

import pytest


def test_registered_providers_filters_by_id(processing):
    providers = registered_providers(["native"])
    assert len(providers) == 1
    assert providers[0].id() == "native"


def test_registered_providers_unknown_id(processing):
    with pytest.raises(PluginLoadError, match="No registered provider"):
        registered_providers(["does-not-exist"])


def test_extract_native_provider(processing):
    doc = build_documentation(registered_providers(["native"]))
    assert len(doc.providers) == 1

    provider = doc.providers[0]
    assert provider.id == "native"
    assert provider.long_name
    assert provider.algorithms

    # Every algorithm has a stable id and a display name.
    for alg in provider.algorithms:
        assert alg.id.startswith("native:")
        assert alg.display_name


def test_extract_buffer_algorithm(processing):
    provider = registered_providers(["native"])[0]
    buffer = next(a for a in provider.algorithms() if a.id() == "native:buffer")

    info = extract_algorithm(buffer)
    assert info.id == "native:buffer"
    assert info.display_name == "Buffer"
    assert info.group

    param_names = {p.name for p in info.parameters}
    assert {"INPUT", "DISTANCE"} <= param_names

    output_names = {o.name for o in info.outputs}
    assert "OUTPUT" in output_names
