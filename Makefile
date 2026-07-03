SHELL:=bash

export MODULE_NAME=src/qgis_processing_doc

-include .localconfig.mk

#
# Configure
#

# Check if uv is available
$(eval UV_PATH=$(shell which uv))
ifdef UV_PATH
ifdef VIRTUAL_ENV
# Always prefer active environment
ACTIVE_VENV=--active
endif
UV=uv run $(ACTIVE_VENV)
endif


REQUIREMENT_GROUPS= \
	dev \
	tests \
	doc \
	$(NULL)

.PHONY: update-requirements

REQUIREMENTS=$(patsubst %, requirements/%.txt, $(REQUIREMENT_GROUPS))

update-requirements: $(REQUIREMENTS)

# Require uv (https://docs.astral.sh/uv/) for extracting
# infos from project's dependency-groups
requirements/%.txt: uv.lock
	@echo "Updating requirements for '$*'"; \
	uv export --format requirements.txt \
		--no-annotate \
		--no-editable \
		--no-hashes \
		--only-group $* \
		-q -o requirements/$*.txt; 


#
# Static analysis
#

LINT_TARGETS=$(MODULE_NAME) $(EXTRA_LINT_TARGETS) tests

lint:: 
	@ $(UV) ruff check  --output-format=concise $(LINT_TARGETS)

lint:: typecheck

lint-fix:
	@ $(UV) ruff check --fix $(LINT_TARGETS)

format:
	@ $(UV) ruff format $(LINT_TARGETS) 

typecheck:
	@ $(UV) mypy $(LINT_TARGETS)

scan:
	@ $(UV) bandit -r $(MODULE_NAME) $(SCAN_OPTS)


# Database rules
-include database.mk

#
# Tests
#

test::
	$(UV) pytest -v tests

#
# Test using docker image
#

ifdef REGISTRY_URL
REGISTRY_PREFIX=$(REGISTRY_URL)/
else
REGISTRY_PREFIX=3liz/
endif

#
# Update the project's environment
#
sync:
	@echo "Synchronizing python's environment with frozen dependencies"
	@uv sync --all-groups --frozen $(ACTIVE_VENV) 

#
# Coverage
#

# Run tests coverage
covtests:
	@echo "Running coverage tests"
	@ $(UV) coverage run -m pytest tests/

coverage: covtests
	@echo "Building coverage html"
	@ $(UV) coverage html

#
# Code management
#

# Display a summary of codes annotations
show-annotation-%:
	@grep -nR --color=auto --include=*.py '# $*' $(MODULE_NAME)/ -A4 || true

# Output variable
echo-variable-%:
	@echo "$($*)"
