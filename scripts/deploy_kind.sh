#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PATH="$PWD/.tools:$PATH"
mkdir -p tmp
export TMPDIR="$PWD/tmp"

if ! kind get clusters | grep -qx lab7; then
  kind create cluster --name lab7
fi
kubectl config use-context kind-lab7

docker build --network host -f gateway/Dockerfile -t lab7-gateway:local .
docker build --network host -f storage_service/Dockerfile -t lab7-storage:local .
kind load docker-image --name lab7 lab7-gateway:local lab7-storage:local

umask 077
if [[ ! -f k8s/secret.yaml ]]; then
  db_password="${LAB7_DB_PASSWORD:-$(openssl rand -hex 24)}"
  diagnostic_token="${LAB7_DIAGNOSTIC_TOKEN:-$(openssl rand -hex 24)}"
  kubectl create secret generic lab7-secrets \
    --from-literal="POSTGRES_PASSWORD=$db_password" \
    --from-literal="DIAGNOSTIC_TOKEN=$diagnostic_token" \
    --dry-run=client -o yaml > k8s/secret.yaml
fi

kubectl apply -f k8s/
kubectl rollout status deployment/db --timeout=180s
kubectl rollout restart deployment/gateway deployment/storage
kubectl rollout status deployment/storage --timeout=180s
kubectl rollout status deployment/gateway --timeout=180s
kubectl get pods,svc
