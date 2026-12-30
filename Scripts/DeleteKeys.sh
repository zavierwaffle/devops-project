#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly KEYS_DIR="${SCRIPT_DIR}/Keys"

cd "${KEYS_DIR}" &&
rm -f id_rsa*
