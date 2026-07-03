This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Project Overview

This is a command line tool for generating documentation for QGIS processing plugins. 
The project uses the QGIS processing API for extracting information about inputs and outputs.

## Workflow

* Load the QGIS plugin providers from a QGIS plugin source.
* Extract provider information: name, long name, version, icon
* For each provider extract algorithms information: name, display name, help string, help urls, 
  documentation flags. 
* For each algorithm extract input parameters definition and output definitions information: name, description, help
  string.
* From all extracted information, the program generates a json that will be used for feeding Jinja2 templates.
* The Jinja2 templates render the extracted information into Markdown documentation.

## Architecture

The extraction pipeline is a chain of small modules under `src/qgis_processing_doc/`:

* `models.py` — pydantic models (`Documentation` -> `ProviderInfo` -> `AlgorithmInfo` ->
  `ParameterInfo`/`OutputInfo`). These are the **serialization contract**: their JSON is what
  feeds the templates. `extra="forbid"` is set, so adding a field to the extractor requires
  adding it to the model first.
* `extractor.py` — `extract_*` functions turn live QGIS objects into the models;
  `build_documentation(providers)` builds the root `Documentation`.
* `loader.py` — obtains providers, either from a plugin source (`load_plugin_providers`) or from
  the already registered ones (`registered_providers`). Raises `PluginLoadError`.
* `qgis.py` — `qgis_application()` context manager boots a headless QGIS (offscreen Qt platform)
  and initializes the processing framework so native providers are available. Any code touching
  the QGIS API must run inside this context.
* `render.py` — `render_markdown(documentation, output_dir, template_dir=None)` renders the
  models to Markdown files (`index.md` + one `<provider id>.md` per provider) and returns the
  written paths.
* `cli.py` — the `click` command line (see below).
* `templates/` — the Jinja2 templates and `make_environment()` (see the templates section).

Imports from `qgis.*` / `processing.*` must stay lazy (inside functions or under
`TYPE_CHECKING`) so the package remains importable without a QGIS environment.

## Command line

Entry point: `qgis-processing-doc` (`cli.py:main`). Commands:

* `generate` — extract and produce output.
  * `-p/--plugin DIR` load providers from a plugin source (otherwise the registered providers).
  * `--provider ID` restrict to given provider ids (repeatable).
  * `-o/--output FILE` write the JSON to a file.
  * `-m/--markdown DIR` render the Markdown documentation into a directory.
  * `--template-dir DIR` render Markdown from custom templates instead of the bundled ones.
  * `--indent N` JSON indentation.
  * When neither `--output` nor `--markdown` is given, the JSON is printed to stdout.
* `list` — list available providers and their algorithm count.

# Setup & Development

* Build tool: uv
* Upgrade requirements: `uv lock -U && make update-requirements`
* Handle command line inputs with the `click` package.
* Use `pydantic` as model class for extracted information and json generation.
* Install dependencies with uv.
* Use the current python virtual env if it exists.
* Do not install qgis as dependency, it must be already available in the environment.
* QGIS is provided by packages installed system wide with a virtual env created with the `--system-site-packages`, or the QGIS docker image used by `make docker-test`, never by uv. Install the package in editable mode into the active venv instead
  (`uv pip install -e .`). The `make` targets already run against the active venv (`uv run --active`).

## templates

* Jinja2 templates are located in `src/qgis_processing_doc/templates/` folder.
* Templates render **Markdown** (not HTML). Build the environment with
  `templates.make_environment()` — it is tuned for Markdown output
  (`trim_blocks`/`lstrip_blocks`, autoescape off) and loads the bundled templates; pass a custom
  `loader` (e.g. `FileSystemLoader`) to render from elsewhere. Because whitespace is trimmed,
  be careful with block tags: a trailing `-%}` can eat needed indentation/blank lines.
* Template files and their render context:
  * `index.md.j2` — index of all providers (context: `documentation`).
  * `provider.md.j2` — one page per provider, algorithms grouped by group (context: `provider`,
    optional `hide_deprecated`).
  * `algorithm.md.j2` — standalone page for a single algorithm (context: `algorithm`,
    optional `provider`).
  * `macros.md.j2` — reusable macros (badges, parameter/output tables, full algorithm section),
    imported by the templates above.
* Templates access data by attribute, so they work with both the pydantic models and the plain
  dicts from the generated JSON.
* Sample rendered output (from fake data) lives in `docs/sample/`.

# Testing and Code Quality

* Lint: `make lint`
* Format: `make format`
* Typecheck: `make typecheck`
* Run tests: `make test`
* Run single test: `pytest test/path_to_test.py::test_name -v`
* Run tests in a QGIS docker image: `make docker-test` (uses `3liz/qgis-platform`, `QGIS_VERSION` selectable).

Note: tests that exercise extraction need a QGIS environment (they use `pytest-qgis` and the
`processing` fixture in `tests/conftest.py`). Tests for the models, CLI wiring and Markdown
rendering (`test_models.py`, `test_cli.py`, `test_render.py`) are QGIS-independent and run
anywhere — keep new pure-python logic testable without QGIS.

# Code Style

* Python: snake_case for functions/variables, PascalCase for classes
* Types: Add type annotations for all parameters and returns but Do not add type
  return type annotation when return `None` is implicit.
* Classes: prefer `dataclass` over dictionary.
