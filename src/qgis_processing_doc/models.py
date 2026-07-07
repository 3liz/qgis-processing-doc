"""Pydantic models describing extracted QGIS processing informations.

These models are the serialization contract of the tool: the JSON produced
from them is what feeds the downstream Jinja templates.
"""

from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BaseInfo(BaseModel):
    """Base class for every extracted information model."""

    model_config = ConfigDict(extra="forbid")


class ParameterInfo(BaseInfo):
    """Information extracted from a processing input parameter definition."""

    name: str
    description: str
    type: str
    help: str | None = None
    default: Any = None
    optional: bool = False
    advanced: bool = False
    hidden: bool = False
    flags: list[str] = Field(default_factory=list)


class OutputInfo(BaseInfo):
    """Information extracted from a processing output definition."""

    name: str
    description: str
    type: str


class AlgorithmInfo(BaseInfo):
    """Information extracted from a processing algorithm."""

    id: str
    name: str
    display_name: str
    group: str = ""
    group_id: str = ""
    short_description: str | None = None
    short_help_string: str | None = None
    help_url: str | None = None
    tags: list[str] = Field(default_factory=list)
    deprecated: bool = False
    hidden_from_toolbox: bool = False
    hidden_from_modeler: bool = False
    known_issues: bool = False
    flags: list[str] = Field(default_factory=list)
    parameters: list[ParameterInfo] = Field(default_factory=list)
    outputs: list[OutputInfo] = Field(default_factory=list)
    capture: Path | None = None


class ProviderInfo(BaseInfo):
    """Information extracted from a processing provider."""

    id: str
    name: str
    long_name: str
    version: str | None = None
    icon: str | None = None
    algorithms: list[AlgorithmInfo] = Field(default_factory=list)


class Documentation(BaseInfo):
    """Root document aggregating every extracted provider.

    This is the top level object serialized to JSON.
    """

    providers: list[ProviderInfo] = Field(default_factory=list)
