"""Extraction of documentation informations from QGIS processing objects.

Every ``extract_*`` function turns a live QGIS object into the corresponding
pydantic model defined in :mod:`qgis_processing_doc.models`.
"""
from __future__ import annotations

import os

from pathlib import Path
from typing import TYPE_CHECKING, Any

from .models import AlgorithmInfo, Documentation, OutputInfo, ParameterInfo, ProviderInfo

if TYPE_CHECKING:
    from qgis.core import (
        QgsProcessingAlgorithm,
        QgsProcessingOutputDefinition,
        QgsProcessingParameterDefinition,
        QgsProcessingProvider,
    )


def _jsonify(value: Any) -> Any:
    """Return a JSON serializable representation of a parameter value.

    QGIS default values may be arbitrary python or Qt objects; anything that
    is not a JSON primitive is coerced to its string representation.
    """
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple)):
        return [_jsonify(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _jsonify(v) for k, v in value.items()}
    return str(value)


def _flag_set(value: int, flags: dict[str, int]) -> list[str]:
    """Return the names of the flags set in the bitmask ``value``."""
    return [name for name, bit in flags.items() if bit and value & bit == bit]


def _text_or_none(value: str | None) -> str | None:
    """Normalize an empty QGIS string to ``None``."""
    return value or None


def extract_parameter(param: QgsProcessingParameterDefinition) -> ParameterInfo:
    """Extract information from an input parameter definition."""
    from qgis.core import QgsProcessingParameterDefinition

    # The flag members are runtime attributes of the sip-generated class;
    # type it as Any so static analysis does not trip on the Qt enum members.
    definition: Any = QgsProcessingParameterDefinition
    param_flags = {
        "advanced": int(definition.FlagAdvanced),
        "hidden": int(definition.FlagHidden),
        "optional": int(definition.FlagOptional),
    }
    value = int(param.flags())
    names = _flag_set(value, param_flags)
    return ParameterInfo(
        name=param.name(),
        description=param.description(),
        type=param.type(),
        help=_text_or_none(param.help()),
        default=_jsonify(param.defaultValue()),
        optional="optional" in names,
        advanced="advanced" in names,
        hidden="hidden" in names,
        flags=names,
    )


def extract_output(output: QgsProcessingOutputDefinition) -> OutputInfo:
    """Extract information from an output definition."""
    return OutputInfo(
        name=output.name(),
        description=output.description(),
        type=output.type(),
    )


def _screen_capture(alg: QgsProcessingAlgorithm) -> Path | None:
    """Find a screen capture for this algorithm"""
    if assets := os.getenv("QGIS_ALG_SCREEN_CAPTURE"):
        name = alg.id().replace(":", "-")
        path = Path(assets).joinpath(name)
        for sfx in (".png", ".jpg"):
            file = path.with_suffix(sfx)
            if file.exists():
                return file

    return None

def extract_algorithm(alg: QgsProcessingAlgorithm) -> AlgorithmInfo:
    """Extract information from a processing algorithm."""
    from qgis.core import QgsProcessingAlgorithm

    algorithm: Any = QgsProcessingAlgorithm
    alg_flags = {
        "deprecated": int(algorithm.FlagDeprecated),
        "hide_from_toolbox": int(algorithm.FlagHideFromToolbox),
        "hide_from_modeler": int(algorithm.FlagHideFromModeler),
        "known_issues": int(algorithm.FlagKnownIssues),
        "requires_project": int(algorithm.FlagRequiresProject),
    }
    value = int(alg.flags())
    names = _flag_set(value, alg_flags)

    return AlgorithmInfo(
        id=alg.id(),
        name=alg.name(),
        display_name=alg.displayName(),
        group=alg.group(),
        group_id=alg.groupId(),
        short_description=_text_or_none(alg.shortDescription()),
        short_help_string=_text_or_none(alg.shortHelpString()),
        help_url=_text_or_none(alg.helpUrl()),
        tags=list(alg.tags()),
        deprecated="deprecated" in names,
        hidden_from_toolbox="hide_from_toolbox" in names,
        hidden_from_modeler="hide_from_modeler" in names,
        known_issues="known_issues" in names,
        flags=names,
        parameters=[extract_parameter(p) for p in alg.parameterDefinitions()],
        outputs=[extract_output(o) for o in alg.outputDefinitions()],
        capture=_screen_capture(alg),
    )


def extract_provider(provider: QgsProcessingProvider) -> ProviderInfo:
    """Extract information from a processing provider and its algorithms."""
    return ProviderInfo(
        id=provider.id(),
        name=provider.name(),
        long_name=provider.longName(),
        version=_text_or_none(provider.versionInfo()),
        icon=_text_or_none(provider.svgIconPath()),
        algorithms=[extract_algorithm(a) for a in provider.algorithms()],
    )


def build_documentation(providers: list[QgsProcessingProvider]) -> Documentation:
    """Build the root documentation model from a list of providers."""
    return Documentation(providers=[extract_provider(p) for p in providers])
