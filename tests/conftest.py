"""Shared fixtures for the test suite.

Tests that need the QGIS processing registry depend on the ``processing``
fixture, which initializes the processing framework on top of the QGIS
application started by ``pytest-qgis``.
"""

import pytest


@pytest.fixture(scope="session")
def processing(qgis_app):
    """Initialize the QGIS processing framework for the test session."""
    from qgis_processing_doc.qgis import _init_processing

    _init_processing()
    return qgis_app
