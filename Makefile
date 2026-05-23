SHELL := /bin/bash

QA_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
PYTHON ?= python3
VENV := $(QA_ROOT)/.venv
PIP := $(VENV)/bin/pip
PYTEST := $(VENV)/bin/pytest

CONFIG ?= $(QA_ROOT)/config/ios_simulator.example.yml
REPORTS_ROOT := $(QA_ROOT)/reports
SUITE ?= v1.0.1-1
SUITE_SAFE := $(subst -,_,$(subst .,_,$(SUITE)))

.PHONY: help install doctor build-sim install-sim seed-sim seed-photos test test-html smoke smoke-html regression collect reports-clean allure-clean

help:
	@printf '%s\n' \
		'Available targets:' \
		'  install      - create "xiang mang mu1/.venv" and install Python dependencies' \
		'  doctor       - verify Python/Appium/Xcode/Flutter prerequisites' \
		'  build-sim    - build furnish for iOS simulator' \
		'  install-sim  - install furnish into the booted simulator' \
		'  seed-sim     - seed simulator preferences for deterministic smoke tests' \
		'  seed-photos  - add a deterministic image into the booted simulator photo library' \
		'  test         - run the default UI automation suite (alias of smoke)' \
		'  test-html    - alias of test' \
		'  smoke        - run smoke tests (default SUITE=v1.0.1-1), e.g. make test SUITE=v1.0.1-2' \
		'  smoke-html   - alias of smoke' \
		'  regression   - run regression tests, archive saved as reports/regression_YYYYMMDD_HHMMSS/' \
		'  collect      - pytest collect-only with the simulator config' \
		'  reports-clean- remove generated run archives under reports/' \
		'  allure-clean - alias of reports-clean'

$(VENV)/bin/python:
	$(PYTHON) -m venv $(VENV)

install: $(VENV)/bin/python
	$(PIP) install --upgrade pip
	$(PIP) install -r $(QA_ROOT)/requirements.txt

doctor:
	$(QA_ROOT)/scripts/doctor.sh

build-sim:
	$(QA_ROOT)/scripts/build_ios_simulator.sh

install-sim:
	$(QA_ROOT)/scripts/install_ios_simulator.sh

seed-sim:
	$(QA_ROOT)/scripts/seed_ios_simulator_state.sh

seed-photos:
	$(QA_ROOT)/scripts/seed_ios_simulator_photos.sh

test: smoke

test-html: test

smoke:
	@test -f $(PYTEST) || $(MAKE) install
	@RUN_ID="smoke_$(SUITE)_$$(date +%Y%m%d_%H%M%S)" ; \
	RUN_DIR="$(REPORTS_ROOT)/$$RUN_ID" ; \
	mkdir -p "$$RUN_DIR" ; \
	echo "Run archive: $$RUN_DIR" ; \
	cd $(QA_ROOT) && QA_DEVICE_CONFIG=$(CONFIG) QA_REPORT_DIR="$$RUN_DIR" $(PYTEST) tests/test_smoke_$(SUITE_SAFE).py --alluredir="$$RUN_DIR/allure-results" --html="$$RUN_DIR/pytest-smoke-$(SUITE).html" --self-contained-html

smoke-html: smoke

regression:
	@test -f $(PYTEST) || $(MAKE) install
	@RUN_ID="regression_$$(date +%Y%m%d_%H%M%S)" ; \
	RUN_DIR="$(REPORTS_ROOT)/$$RUN_ID" ; \
	mkdir -p "$$RUN_DIR" ; \
	echo "Run archive: $$RUN_DIR" ; \
	cd $(QA_ROOT) && QA_DEVICE_CONFIG=$(CONFIG) QA_REPORT_DIR="$$RUN_DIR" $(PYTEST) -m regression --alluredir="$$RUN_DIR/allure-results" --html="$$RUN_DIR/pytest-regression.html" --self-contained-html

collect: install
	cd $(QA_ROOT) && QA_DEVICE_CONFIG=$(CONFIG) $(PYTEST) --collect-only

reports-clean:
	find $(REPORTS_ROOT) -mindepth 1 -maxdepth 1 ! -name '.gitkeep' ! -name 'README.md' -exec rm -rf {} +

allure-clean: reports-clean
