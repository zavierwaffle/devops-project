#!/usr/bin/env bash

set -euo pipefail

readonly POOL='devops_project_pool'

for vol_basename in control worker
do
	for vol_name in "devops_project_${vol_basename}.qcow2" "devops_project_${vol_basename}_init.iso"
	do
		virsh vol-delete "${vol_name}" --pool "${POOL}" || true
	done
done

virsh pool-destroy "${POOL}" || true
virsh pool-delete "${POOL}" || true
virsh pool-undefine "${POOL}" || true
