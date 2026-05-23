#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QA_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
CONFIG_PATH="${QA_DEVICE_CONFIG:-$QA_ROOT/config/ios_simulator.example.yml}"
SUITE="${SUITE:-v1.0.1-1}"
SUITE_SAFE="${SUITE//./_}"
SUITE_SAFE="${SUITE_SAFE//-/_}"
TEST_FILE="$QA_ROOT/tests/test_smoke_$SUITE_SAFE.py"

if [ ! -x "$QA_ROOT/.venv/bin/pytest" ]; then
  echo '"xiang mang mu1/.venv" not found. Run: make install' >&2
  exit 1
fi

if [ ! -f "$TEST_FILE" ]; then
  echo "Test file not found: $TEST_FILE" >&2
  echo "Expected suite usage: SUITE=v1.0.1-1 $0" >&2
  exit 1
fi

RUN_ID="smoke_${SUITE}_$(date +%Y%m%d_%H%M%S)"
RUN_DIR="${QA_REPORT_DIR:-$QA_ROOT/reports/$RUN_ID}"
mkdir -p "$RUN_DIR"
echo "Run archive: $RUN_DIR"

cd "$QA_ROOT"
QA_DEVICE_CONFIG="$CONFIG_PATH" QA_REPORT_DIR="$RUN_DIR" ./.venv/bin/pytest "tests/test_smoke_$SUITE_SAFE.py" --alluredir="$RUN_DIR/allure-results" --html="$RUN_DIR/pytest-smoke-$SUITE.html" --self-contained-html
