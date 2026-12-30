#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly CLOUD_IMAGE_FILENAME='ubuntu-24.04-server-cloudimg-amd64.img'
readonly CLOUD_IMAGE_URL="https://cloud-images.ubuntu.com/releases/noble/release/${CLOUD_IMAGE_FILENAME}"
readonly CLOUD_IMAGE="${SCRIPT_DIR}/${CLOUD_IMAGE_FILENAME}"

wget -O "${CLOUD_IMAGE}" "${CLOUD_IMAGE_URL}"
