#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QA_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PROJECT_ROOT="$(cd "$QA_ROOT/.." && pwd)"
SIMULATOR_NAME="${IOS_DEVICE_NAME:-iPhone 15}"
BUNDLE_ID="${IOS_BUNDLE_ID:-com.qb.zhuangxiu}"

UDID="$(xcrun simctl list devices available | awk -v name="$SIMULATOR_NAME" '$0 ~ name {gsub(/[()]/, "", $NF); print $NF; exit}')"
if [ -z "$UDID" ]; then
  echo "Simulator not found: $SIMULATOR_NAME" >&2
  exit 1
fi

open -a Simulator
xcrun simctl boot "$UDID" >/dev/null 2>&1 || true
xcrun simctl bootstatus "$UDID" -b
xcrun simctl terminate "$UDID" "$BUNDLE_ID" >/dev/null 2>&1 || true

DATA_DIR="$(xcrun simctl get_app_container "$UDID" "$BUNDLE_ID" data)"
PLIST_PATH="$DATA_DIR/Library/Preferences/$BUNDLE_ID.plist"

write_bool() {
  local key="$1"
  local value="$2"
  /usr/bin/defaults write "$PLIST_PATH" "$key" -bool "$value"
}

write_string() {
  local key="$1"
  local value="$2"
  /usr/bin/defaults write "$PLIST_PATH" "$key" -string "$value"
}

write_int() {
  local key="$1"
  local value="$2"
  /usr/bin/defaults write "$PLIST_PATH" "$key" -int "$value"
}

write_bool "agreement_accepted" true
write_bool "flutter.agreement_accepted" true
write_bool "furnish_has_launched" true
write_bool "flutter.furnish_has_launched" true
write_bool "furnish_is_permanent" true
write_bool "flutter.furnish_is_permanent" true
write_string "furnish_vip_type" "permanent"
write_string "flutter.furnish_vip_type" "permanent"
write_int "furnish_token_balance" 999
write_int "flutter.furnish_token_balance" 999

echo "Seeded simulator state at: $PLIST_PATH"
echo "Seed keys: agreement accepted / launched / permanent vip / token balance"

