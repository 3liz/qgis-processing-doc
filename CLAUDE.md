This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Project Overview

This is a command line tool for generating documentation for QGIS processing plugin. 
The project use the QGIS processing api for extracting informations about inputs and outputs.

## Workflow

* Load the QGIS plugin providers from a QGIS plugin source.
* Extract provider information: name, long name, version, icon
* For each provider extract algorihms informations: name, display name, help string, help urls, 
  documentation flags. 
* For each algoritms extract input parameters definition and output definitions informations: name, description, help
  string.
* From all extracted informations, the program generate a json that will be used for for feeding Jinja2 templates.

# Setup & Developpment

* Build tool: uv
* Ugrade requirements: `uv lock -U && make update-requirements`
* Handle command line inputs with the `click` package.
* Use `pydantic` as model class for  extracted informations and json generation.
* Install dependencies with uv.
* Use the current python virtual env if it exists.
* Do not install qgis as dependency, it must be already available in the environment.

## templates

* Jinja2 templates are located in `src/qgis_processing_doc/templates/` folder

# Testing and Code Quality

* Lint: `make lint`
* Format: `make format`
* Typecheck: `make typecheck`
* Run tests: `make test`
* Run single test: `pytest test/path_to_test.py::test_name -v`


Note: the tests runs only if there is a QGIS environment installed.

# Code Style

* Python: snake_case for functions/variables, PascalCase for classes
* Types: Add type annotations for all parameters and returns but Do not add type
  return type annotation when return `None` is implicit.
* Classes: prefer `dataclass` over dictionnary.
