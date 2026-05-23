#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QA_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PROJECT_ROOT="$(cd "$QA_ROOT/.." && pwd)"
FURNISH_DIR="$PROJECT_ROOT/furnish"

cd "$FURNISH_DIR"
flutter build ios --simulator --debug

