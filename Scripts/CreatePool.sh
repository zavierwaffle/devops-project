#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly VIRTUAL_DISKS_DIR="${SCRIPT_DIR}/Pool"
readonly PREFIX='devops_project'
readonly POOL="${PREFIX}_pool"
readonly CLOUD_IMAGE="${SCRIPT_DIR}/ubuntu-24.04-server-cloudimg-amd64.img"

mkdir -p "${VIRTUAL_DISKS_DIR}"

virsh pool-define-as "${POOL}" dir --target "${VIRTUAL_DISKS_DIR}"
virsh pool-start "${POOL}"

for vol_basename in control worker
do
	vol_name="devops_project_${vol_basename}.qcow2"
	virsh vol-create-as "${POOL}" "${vol_name}" 8G --format qcow2
	virsh vol-upload "${vol_name}" "${CLOUD_IMAGE}" --pool "${POOL}"
done
