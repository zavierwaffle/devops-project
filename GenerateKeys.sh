#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly KEYS_DIR="${SCRIPT_DIR}/Keys"

mkdir -pv "${KEYS_DIR}"
ssh-keygen -q -t rsa -b 4096 -f "${KEYS_DIR}/id_rsa" -N "" <<<y >/dev/null 2>&1
