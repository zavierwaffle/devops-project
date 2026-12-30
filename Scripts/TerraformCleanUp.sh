#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly TERRAFORM_DIR="${SCRIPT_DIR}/Terraform"

cd "${TERRAFORM_DIR}" &&
rm -rf *tfstate* .terraform.lock.hcl .terraform/
