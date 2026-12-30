#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly K8S_DIR="${SCRIPT_DIR}/K8s"
readonly INIT_SQL="${SCRIPT_DIR}/Application/DataBase/init.sql"
readonly PREFIX='devops-project'
readonly TIMEOUT=300s

export KUBECONFIG="${SCRIPT_DIR}/kubeconfig"

# Get ready init.sql with datbase schemas for application.
kubectl create configmap ${PREFIX}-application-database-init \
    --from-file=init.sql="${INIT_SQL}" \
    --dry-run=client -o yaml | kubectl apply -f -

# Deploy application.
kubectl apply -f "${K8S_DIR}/postgres.yaml"
kubectl apply -f "${K8S_DIR}/backend.yaml"
kubectl apply -f "${K8S_DIR}/frontend.yaml"

# Wait for application to run.
kubectl rollout status deployment/${PREFIX}-application-database --timeout=${TIMEOUT}
kubectl rollout status deployment/${PREFIX}-application-backend --timeout=${TIMEOUT}
kubectl rollout status deployment/${PREFIX}-application-frontend --timeout=${TIMEOUT}
