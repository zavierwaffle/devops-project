#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly CLOUD_IMAGE_FILENAME='ubuntu-24.04-server-cloudimg-amd64.img'
readonly CLOUD_IMAGE="${SCRIPT_DIR}/${CLOUD_IMAGE_FILENAME}"
readonly TERRAFORM_DIR="${SCRIPT_DIR}/Terraform"
readonly PREFIX='devops_project'
readonly POOL="${PREFIX}_pool"
readonly CONTROL_DISK="${PREFIX}_control.qcow2"
readonly WORKER_DISK="${PREFIX}_worker.qcow2"
readonly PUB_KEY="${SCRIPT_DIR}/Keys/id_rsa.pub"
readonly USERNAME='endministrator'

cd "${TERRAFORM_DIR}" &&
terraform apply -auto-approve \
                -var="devops_project_pool_name=${POOL}" \
                -var="devops_project_control_disk_name=${CONTROL_DISK}" \
                -var="devops_project_worker_disk_name=${WORKER_DISK}" \
                -var="devops_project_ssh_pub_key_path=${PUB_KEY}" \
                -var="devops_project_username=${USERNAME}"
