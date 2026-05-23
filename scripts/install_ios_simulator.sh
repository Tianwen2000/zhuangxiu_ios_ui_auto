#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QA_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PROJECT_ROOT="$(cd "$QA_ROOT/.." && pwd)"
FURNISH_DIR="$PROJECT_ROOT/furnish"
SIMULATOR_NAME="${IOS_DEVICE_NAME:-iPhone 15}"
APP_PATH="$FURNISH_DIR/build/ios/iphonesimulator/Runner.app"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing command: $1" >&2
    exit 1
  fi
}

require_cmd xcrun
require_cmd open

if [ ! -d "$APP_PATH" ]; then
  echo "Simulator app not found: $APP_PATH" >&2
  echo 'Run: make -C "xiang mang mu1" build-sim' >&2
  exit 1
fi

UDID="$(xcrun simctl list devices available | awk -v name="$SIMULATOR_NAME" '$0 ~ name {gsub(/[()]/, "", $NF); print $NF; exit}')"

if [ -z "$UDID" ]; then
  echo "Simulator not found: $SIMULATOR_NAME" >&2
  exit 1
fi

open -a Simulator
xcrun simctl boot "$UDID" >/dev/null 2>&1 || true
xcrun simctl bootstatus "$UDID" -b
xcrun simctl install "$UDID" "$APP_PATH"
echo "Installed $APP_PATH to simulator $SIMULATOR_NAME ($UDID)"
