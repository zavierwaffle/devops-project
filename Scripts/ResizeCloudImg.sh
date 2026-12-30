#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly CLOUD_IMAGE_FILENAME='ubuntu-24.04-server-cloudimg-amd64.img'
readonly CLOUD_IMAGE="${SCRIPT_DIR}/${CLOUD_IMAGE_FILENAME}"

original_image_size=$(qemu-img info "${CLOUD_IMAGE}" 2>/dev/null | grep "virtual size:" | grep -oP '[\d.]+ bytes' | awk '{print $1}')
original_image_size_in_mb=$((original_image_size / 1024 / 1024))

if [ "${original_image_size_in_mb}" -lt 8192 ]
then
	qemu-img resize "${CLOUD_IMAGE}" 8G
fi
