#!/usr/bin/env bash
set -euo pipefail

YAML_FILE="$1"
kubectl apply -f "${YAML_FILE}"

