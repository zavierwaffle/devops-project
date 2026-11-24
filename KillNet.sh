#!/usr/bin/env bash

set -euo pipefail

readonly NET='devops_project_net'

virsh net-destroy "${NET}" || true
virsh net-undefine "${NET}" || true
