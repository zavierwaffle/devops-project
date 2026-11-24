#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly TERRAFORM_DIR="${SCRIPT_DIR}/Terraform"
readonly KEYS_DIR="${SCRIPT_DIR}/Keys"
readonly PREFIX='devops_project'
readonly CONTROL_IP="${PREFIX}_control_ip"

control_ip=$(cd "${TERRAFORM_DIR}" && terraform output -raw "${CONTROL_IP}")

ssh -i "${KEYS_DIR}/id_rsa" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null endministrator@${control_ip} "cloud-init status -w -l" || true
