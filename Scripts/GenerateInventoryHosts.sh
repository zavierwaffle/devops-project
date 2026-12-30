#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly TERRAFORM_DIR="${SCRIPT_DIR}/Terraform"
readonly KEYS_DIR="${SCRIPT_DIR}/Keys"
readonly ANSIBLE_DIR="${SCRIPT_DIR}/Ansible"
readonly INVENTORY="${ANSIBLE_DIR}/inventories/hosts.ini"
readonly PREFIX='devops_project'
readonly CONTROL_IP="${PREFIX}_control_ip"
readonly WORKER_IP="${PREFIX}_worker_ip"
readonly USERNAME='endministrator'

# Get Terraform's generated IP.
control_ip=$(cd "${TERRAFORM_DIR}" && terraform output -raw "${CONTROL_IP}")
worker_ip=$(cd "${TERRAFORM_DIR}" && terraform output -raw "${WORKER_IP}")

# Wait for cloud-init finish its job. VM may reboot.
for ip in "${control_ip}" "${worker_ip}"
do
	ssh -i "${KEYS_DIR}/id_rsa" -o StrictHostKeyChecking=no ${USERNAME}@${ip} "cloud-init status -w -l" || true
done

# Generate hosts.ini for Ansible.
cat > "${INVENTORY}" <<EOF
# hosts.ini

[devops_project_control]
${control_ip} ansible_user=${USERNAME}

[devops_project_worker]
${worker_ip} ansible_user=${USERNAME}

[devops_project:children]
devops_project_control
devops_project_worker
EOF
