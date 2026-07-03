# qgis-processing-doc

Command line tool for generating documentation for QGIS processing providers.

It uses the QGIS processing API to extract information about providers,
algorithms, and their input parameters and output definitions, then produces a
JSON document intended to feed Jinja templates.

## Requirements

A working QGIS installation is required at runtime (the tool boots a headless
`QgsApplication`). Python dependencies are managed with [uv](https://docs.astral.sh/uv/).

## Installation from source

```bash
uv sync --all-groups
```

## Usage

The tool extracts information either from a QGIS plugin source or from the
providers already registered by QGIS.

```bash
# Extract from a plugin package and write the documentation JSON
qgis-processing-doc generate --plugin /path/to/plugin -o doc.json

# Extract specific built-in providers to standard output
qgis-processing-doc generate --provider native --provider gdal

# List available providers and their algorithm count
qgis-processing-doc list
```

You can also run it as a module:

```bash
python -m qgis_processing_doc generate --provider native
```

### Extracted information

* **Provider**: id, name, long name, version, icon
* **Algorithm**: id, name, display name, group, short help string, help url,
  tags and documentation flags (deprecated, hidden, known issues, ...)
* **Parameter**: name, description, type, help string, default value, and flags
  (optional, advanced, hidden)
* **Output**: name, description, type

## Development

```bash
make lint        # ruff + mypy
make format      # ruff format
make typecheck   # mypy
make test        # pytest (requires a QGIS environment)
```

Upgrade requirements:

```bash
uv lock -U && make update-requirements
```

## License

MIT — see [LICENSE](LICENSE).
