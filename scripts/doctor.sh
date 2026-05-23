#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QA_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PROJECT_ROOT="$(cd "$QA_ROOT/.." && pwd)"
FURNISH_DIR="$PROJECT_ROOT/furnish"
SIMULATOR_NAME="${IOS_DEVICE_NAME:-iPhone 15}"
APPIUM_SERVER="${APPIUM_SERVER:-http://127.0.0.1:4723}"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing command: $1" >&2
    exit 1
  fi
}

require_cmd python3
require_cmd xcodebuild
require_cmd xcrun
require_cmd flutter

echo "Python: $(python3 --version)"
echo "Xcode: $(xcodebuild -version | head -n 1)"
echo "Flutter: $(flutter --version | head -n 1)"

if command -v appium >/dev/null 2>&1; then
  echo "Appium CLI: $(appium --version)"
else
  echo "Appium CLI: not found"
fi

if [ -d "$FURNISH_DIR" ]; then
  echo "Flutter project detected: $FURNISH_DIR"
else
  echo "furnish project not found: $FURNISH_DIR" >&2
  exit 1
fi

if xcrun simctl list devices available | grep -q "$SIMULATOR_NAME"; then
  echo "Simulator detected: $SIMULATOR_NAME"
else
  echo "Simulator not found: $SIMULATOR_NAME" >&2
fi

if curl -sf "$APPIUM_SERVER/status" >/dev/null 2>&1; then
  echo "Appium server reachable: $APPIUM_SERVER"
else
  echo "Appium server not reachable yet: $APPIUM_SERVER"
fi

echo "Bundle id from source: com.qb.zhuangxiu"

