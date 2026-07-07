"""Render extracted documentation to Markdown using the Jinja templates.

The :func:`render_markdown` function turns a :class:`~qgis_processing_doc.models.Documentation`
model into a set of Markdown files: one ``index.md`` listing every provider and
one ``<provider id>.md`` page per provider (the file names match the links used
by the index template).
"""

from __future__ import annotations

import shutil

from pathlib import Path
from typing import TYPE_CHECKING

from jinja2 import FileSystemLoader

from .templates import make_environment

if TYPE_CHECKING:
    from jinja2 import Environment

    from .models import Documentation

INDEX_TEMPLATE = "index.md.j2"
PROVIDER_TEMPLATE = "provider.md.j2"

#: Sub directory (relative to the output directory) where capture images are copied.
IMAGES_DIRNAME = "images"


def make_render_environment(template_dir: Path | None = None) -> Environment:
    """Return the Jinja environment used for rendering.

    With no ``template_dir`` the bundled templates are used; otherwise templates
    are loaded from the given directory.
    """
    loader = FileSystemLoader(str(template_dir)) if template_dir is not None else None
    return make_environment(loader)


def _copy_captures(documentation: Documentation, output_dir: Path) -> Documentation:
    """Copy algorithm capture images into ``output_dir`` and rewrite their paths.

    Each :attr:`AlgorithmInfo.capture <qgis_processing_doc.models.AlgorithmInfo.capture>`
    pointing to an existing file is copied into the ``images`` sub directory and
    its value is replaced, in a copy of ``documentation``, by a Markdown friendly
    relative path (e.g. ``images/native-buffer.png``) so the templates can embed
    it as an inline image. The original model is left untouched.
    """
    images_dir = output_dir / IMAGES_DIRNAME
    providers = []
    for provider in documentation.providers:
        algorithms = []
        for alg in provider.algorithms:
            if alg.capture is not None:
                source = Path(alg.capture)
                images_dir.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, images_dir / source.name)
                relative = f"{IMAGES_DIRNAME}/{source.name}"
                alg = alg.model_copy(update={"capture": relative})
            algorithms.append(alg)
        providers.append(provider.model_copy(update={"algorithms": algorithms}))
    return documentation.model_copy(update={"providers": providers})


def render_markdown(
    documentation: Documentation,
    output_dir: Path,
    template_dir: Path | None = None,
) -> list[Path]:
    """Render ``documentation`` to Markdown files under ``output_dir``.

    Returns the list of written file paths (index first, then one per provider).
    """
    env = make_render_environment(template_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    documentation = _copy_captures(documentation, output_dir)

    written: list[Path] = []

    index = env.get_template(INDEX_TEMPLATE).render(documentation=documentation)
    index_path = output_dir / "index.md"
    index_path.write_text(index, encoding="utf-8")
    written.append(index_path)

    provider_template = env.get_template(PROVIDER_TEMPLATE)
    for provider in documentation.providers:
        content = provider_template.render(provider=provider)
        path = output_dir / f"{provider.id}.md"
        path.write_text(content, encoding="utf-8")
        written.append(path)

    return written
