#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QA_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
DEFAULT_PHOTO="${QA_ROOT}/../furnish/assets/images/style_transform_before.jpg"
PHOTO_PATH="${QA_GALLERY_IMAGE:-${DEFAULT_PHOTO}}"
DEVICE_ID="${IOS_UDID:-booted}"

if ! command -v xcrun >/dev/null 2>&1; then
  echo "xcrun not found. Install Xcode Command Line Tools first." >&2
  exit 1
fi

if [[ ! -f "${PHOTO_PATH}" ]]; then
  echo "Gallery seed image not found: ${PHOTO_PATH}" >&2
  echo "Set QA_GALLERY_IMAGE=/absolute/path/to/image.jpg to override." >&2
  exit 1
fi

echo "Adding image to iOS simulator photo library:"
echo "  device: ${DEVICE_ID}"
echo "  image : ${PHOTO_PATH}"
xcrun simctl addmedia "${DEVICE_ID}" "${PHOTO_PATH}"
echo "Done."
