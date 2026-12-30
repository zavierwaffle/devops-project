#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly ANSIBLE_DIR="${SCRIPT_DIR}/Ansible"
readonly VMS=(devops_project_control devops_project_worker)

# Wait until both VMs are running.
for vm in "${VMS[@]}"; do
	until virsh list --name | grep -qx "${vm}"; do
		echo "VM ${vm} is not running yet. Waiting..."
		sleep 5
	done
done

# It needs some extra time...
sleep 10s

cd "${ANSIBLE_DIR}" &&
ansible-playbook playbook.yml
