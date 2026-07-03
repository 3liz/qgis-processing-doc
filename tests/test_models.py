"""Tests for the pydantic models (do not require a QGIS environment)."""

import json

from qgis_processing_doc.models import (
    AlgorithmInfo,
    Documentation,
    OutputInfo,
    ParameterInfo,
    ProviderInfo,
)


def test_parameter_defaults():
    param = ParameterInfo(name="INPUT", description="Input layer", type="source")
    assert param.help is None
    assert param.optional is False
    assert param.flags == []


def test_documentation_roundtrip():
    doc = Documentation(
        providers=[
            ProviderInfo(
                id="native",
                name="QGIS",
                long_name="QGIS (native c++)",
                version="3.34",
                algorithms=[
                    AlgorithmInfo(
                        id="native:buffer",
                        name="buffer",
                        display_name="Buffer",
                        group="Vector geometry",
                        parameters=[
                            ParameterInfo(
                                name="DISTANCE",
                                description="Distance",
                                type="distance",
                                default=10,
                            ),
                        ],
                        outputs=[
                            OutputInfo(name="OUTPUT", description="Buffered", type="outputVector"),
                        ],
                    ),
                ],
            ),
        ],
    )

    payload = doc.model_dump_json()
    restored = Documentation.model_validate_json(payload)
    assert restored == doc

    data = json.loads(payload)
    assert data["providers"][0]["algorithms"][0]["parameters"][0]["default"] == 10
