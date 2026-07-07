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


def test_render_markdown_copies_capture_and_embeds_image(tmp_path):
    capture = tmp_path / "native-buffer.png"
    capture.write_bytes(b"\x89PNG fake image")

    documentation = _sample_documentation()
    documentation.providers[0].algorithms[0].capture = capture

    out = tmp_path / "out"
    render_markdown(documentation, out)

    # The image is copied into the output directory ...
    copied = out / "images" / "native-buffer.png"
    assert copied.exists()
    assert copied.read_bytes() == capture.read_bytes()

    # ... and embedded inline with a relative path.
    page = (out / "native.md").read_text(encoding="utf-8")
    assert "![Buffer](images/native-buffer.png)" in page

    # The original model is left untouched.
    assert documentation.providers[0].algorithms[0].capture == capture


def test_render_markdown_no_capture_creates_no_images_dir(tmp_path):
    out = tmp_path / "out"
    render_markdown(_sample_documentation(), out)

    assert not (out / "images").exists()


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
