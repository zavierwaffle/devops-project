#!/usr/bin/env bash

set -euo pipefail

for vm_basename in control worker
do
	vm_name="devops_project_${vm_basename}"
	virsh destroy "${vm_name}" || true
	virsh undefine "${vm_name}" || true
done
