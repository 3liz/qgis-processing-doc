"""Tests for the Markdown rendering (do not require a QGIS environment)."""

from qgis_processing_doc.models import (
    AlgorithmInfo,
    Documentation,
    OutputInfo,
    ParameterInfo,
    ProviderInfo,
)
from qgis_processing_doc.render import render_markdown


def _sample_documentation() -> Documentation:
    return Documentation(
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
                        short_description="Computes a buffer area.",
                        tags=["buffer", "distance"],
                        parameters=[
                            ParameterInfo(
                                name="DISTANCE",
                                description="Distance",
                                type="distance",
                                default=10,
                                advanced=True,
                                flags=["advanced"],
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


def test_render_markdown_writes_expected_files(tmp_path):
    written = render_markdown(_sample_documentation(), tmp_path)

    names = {path.name for path in written}
    assert names == {"index.md", "native.md"}
    assert all(path.exists() for path in written)


def test_render_markdown_index_lists_provider(tmp_path):
    render_markdown(_sample_documentation(), tmp_path)

    index = (tmp_path / "index.md").read_text(encoding="utf-8")
    assert "QGIS Processing Documentation" in index
    assert "[QGIS (native c++)](native.md)" in index


def test_render_markdown_provider_page_contents(tmp_path):
    render_markdown(_sample_documentation(), tmp_path)

    page = (tmp_path / "native.md").read_text(encoding="utf-8")
    assert "# QGIS (native c++)" in page
    assert "### Buffer" in page
    assert "`native:buffer`" in page
    # Parameter row with its flags
    assert "| `DISTANCE` |" in page
    assert "`advanced`" in page
    # Output table
    assert "| `OUTPUT` | `outputVector` | Buffered |" in page


def test_render_markdown_custom_template_dir(tmp_path):
    templates = tmp_path / "templates"
    templates.mkdir()
    (templates / "index.md.j2").write_text(
        "# Custom {{ documentation.providers | length }}\n", encoding="utf-8"
    )
    (templates / "provider.md.j2").write_text("Custom {{ provider.id }}\n", encoding="utf-8")

    out = tmp_path / "out"
    render_markdown(_sample_documentation(), out, template_dir=templates)

    assert (out / "index.md").read_text(encoding="utf-8") == "# Custom 1\n"
    assert (out / "native.md").read_text(encoding="utf-8") == "Custom native\n"
