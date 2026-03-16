#!/usr/bin/env bash
set -euo pipefail

ACR_NAME="$1" # e.g. myacr
ACR_LOGIN_SERVER="${ACR_NAME}.azurecr.io"

# CPU image
docker build -f docker/Dockerfile.cpu -t ${ACR_LOGIN_SERVER}/mnist-train:cpu-v1 .
docker push ${ACR_LOGIN_SERVER}/mnist-train:cpu-v1

# GPU image
docker build -f docker/Dockerfile.gpu -t ${ACR_LOGIN_SERVER}/llm-finetune:gpu-v1 .
docker push ${ACR_LOGIN_SERVER}/llm-finetune:gpu-v1

