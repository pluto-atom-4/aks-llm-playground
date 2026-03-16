# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**aks-llm-playground** is a hands-on learning environment for cost-efficient language model training on Azure Kubernetes Service (AKS). It demonstrates containerized training workflows on Kubernetes, from simple CPU-based MNIST training to GPU-accelerated LLM fine-tuning using QLoRA.

## High-Level Architecture

The project follows a **two-tier training architecture**:

### CPU Training Path
- **Purpose**: Quick baseline training using MNIST dataset
- **Components**:
  - `src/cpu-training/train_cpu.py` – Simple PyTorch model training on MNIST
  - `docker/Dockerfile.cpu` – Python 3.10 slim base, minimal dependencies
  - `k8s/jobs/job-train-cpu.yaml` – Kubernetes Job spec with CPU requests (1-2 CPU, 2-4 GB memory)
- **Flow**: Code → Docker image → ACR → Kubernetes Job

### GPU Training Path
- **Purpose**: LLM fine-tuning using LoRA/QLoRA for cost optimization
- **Components**:
  - `src/llm-training/llm_finetune.py` – HuggingFace Transformers with PEFT (LoRA) for fine-tuning
  - `docker/Dockerfile.gpu` – NVIDIA CUDA 12.1 base, Python 3, HuggingFace stack
  - `k8s/jobs/job-llm-finetune-gpu.yaml` – Kubernetes Job with GPU nodepool selector and tolerations
- **Key Features**:
  - Environment variables for model/dataset selection (MODEL_NAME, DATASET_NAME, OUTPUT_DIR)
  - Quantized 4-bit loading for memory efficiency
  - Volume mounts for checkpoint storage (currently using emptyDir, typically replaced with Blob Storage)
  - GPU request/limits (1 GPU, 2-4 CPU, 16-24 GB memory)

### Deployment Flow
```
Training Script → Dockerfile → Build Image → Push to ACR → Apply Kubernetes YAML → Job runs on AKS
```

## Common Commands

### Building & Pushing Images
```bash
./scripts/build_and_push.sh <ACR_NAME>
```
- Requires Azure login and ACR credentials
- Builds both CPU and GPU images
- Tags images with ACR login server URL
- Pushes to ACR for cluster access

### Submitting Jobs to Kubernetes
```bash
./scripts/submit_job.sh k8s/jobs/job-train-cpu.yaml
./scripts/submit_job.sh k8s/jobs/job-llm-finetune-gpu.yaml
```
- Simple kubectl apply wrapper
- Assumes kubectl is configured and pointing to the target AKS cluster
- Before running GPU jobs, ensure GPU nodepool exists and nodes are ready

### Local Testing
```bash
# CPU training (no GPU required)
cd src/cpu-training
python train_cpu.py

# GPU training (requires GPU locally)
cd src/llm-training
python llm_finetune.py
```

### Kubernetes Debugging
```bash
# Check job status
kubectl get jobs

# View pod logs
kubectl logs -f <pod-name>

# Describe job for events/errors
kubectl describe job <job-name>

# Port-forward to access pod (debugging)
kubectl port-forward pod/<pod-name> <local-port>:<pod-port>
```

## Key Design Patterns

### Environment Configuration
- GPU training uses environment variables for model selection (MODEL_NAME, DATASET_NAME, OUTPUT_DIR)
- Allows reusing the same container image with different training configs
- Set in Kubernetes Job spec under `.spec.template.spec.containers[].env`

### Resource Management
- CPU jobs use moderate resource requests to run on standard node pools
- GPU jobs explicitly request `nvidia.com/gpu: 1` resource
- Resource limits prevent runaway processes (OOM kills at limit exceeded)

### GPU Node Scheduling
- GPU Job manifests use `nodeSelector: agentpool: gpu` to target GPU node pools only
- Requires `tolerations` matching GPU pool taints (key: "sku", value: "gpu")
- Ensures GPU jobs don't interfere with CPU workloads

### Container Image Optimization
- CPU image uses `python:3.10-slim` (minimal footprint)
- GPU image uses `nvidia/cuda:12.1.0-runtime-ubuntu22.04` (CUDA drivers pre-installed)
- Both use `--no-cache-dir` pip flag to reduce layer size
- Dependencies not included in repo; Dockerfiles reference requirements_*.txt files

## Directory Structure

```
.
├── src/
│   ├── cpu-training/        # MNIST training pipeline
│   │   ├── train_cpu.py    # Training script
│   │   └── requirements_cpu.txt (referenced but not in repo)
│   └── llm-training/         # LLM fine-tuning pipeline
│       ├── llm_finetune.py  # Fine-tuning script
│       └── requirements_llm.txt (referenced but not in repo)
├── docker/
│   ├── Dockerfile.cpu       # CPU image definition
│   └── Dockerfile.gpu       # GPU image definition
├── k8s/
│   ├── jobs/                # Kubernetes Job manifests
│   │   ├── job-train-cpu.yaml
│   │   └── job-llm-finetune-gpu.yaml
│   └── deployments/         # Other Kubernetes resources
│       └── nvidia-smi-test.yaml
├── scripts/
│   ├── build_and_push.sh    # Build and ACR push helper
│   └── submit_job.sh        # kubectl apply wrapper
└── docs/
    └── aks-llm-workshop.md  # Workshop curriculum (8 modules)
```

## Important Notes

### Missing Dependencies
- `src/cpu-training/requirements_cpu.txt` and `src/llm-training/requirements_llm.txt` are referenced in Dockerfiles but not present in the repo. These need to be created before building images.

### Kubernetes Prerequisites
- AKS cluster must be running
- kubectl must be configured to access the cluster
- ACR must be accessible from the cluster (imagePullSecrets may be needed)
- For GPU jobs: GPU nodepool must exist with proper taints/tolerations configured

### Azure Integration
- Training assumes Azure resources (AKS cluster, ACR, Blob Storage for checkpoints)
- Blob Storage integration can be added via CSI driver or init containers
- Workshop covers full Azure AI Foundry integration in Module 8

### Cost Optimization
- GPU nodepool uses Spot VMs (via taints in manifests) for lower cost
- QLoRA fine-tuning reduces GPU memory from 80GB to ~16GB for 7B models
- Short training runs and small datasets keep resource consumption minimal

## Development Workflow

1. **Modify training script** (src/*/train_*.py)
2. **Update dependencies** in `pyproject.toml` and run `uv sync`
3. **Build Docker image** locally first: `docker build -f docker/Dockerfile.<type> -t <image-name> .`
4. **Test image locally** if possible (CPU image can run standalone)
5. **Push to ACR** via `./scripts/build_and_push.sh <ACR_NAME>`
6. **Update Kubernetes manifest** with new image tag if needed
7. **Submit job** via `./scripts/submit_job.sh k8s/jobs/job-*.yaml`
8. **Monitor with kubectl** logs/describe commands

For GPU changes, always verify locally that the script works before pushing to avoid expensive GPU job failures.

## Agent Teams & MCP Servers

This project includes specialized MCP (Model Context Protocol) servers and skill orchestrations for different aspects of the workflow:

### MCP Servers

#### 1. Docker Operations Server (`mcp_servers/docker_ops.py`)
Handles containerization tasks:
- `build_image()` – Build Docker images from Dockerfiles
- `push_image()` – Push images to ACR or other registries
- `list_images()` – View available Docker images
- `get_image_details()` – Inspect image metadata

**Use when**: Building images, pushing to ACR, inspecting containers

#### 2. Kubernetes Operations Server (`mcp_servers/k8s_ops.py`)
Manages job submission and monitoring:
- `apply_manifest()` – Submit Jobs, Deployments, etc.
- `get_jobs()` – List jobs and their status
- `get_pod_logs()` – Retrieve pod output and errors
- `describe_job()` – Get detailed job information and events
- `delete_job()` – Remove completed jobs
- `get_node_gpu_status()` – Check GPU availability across cluster

**Use when**: Submitting jobs, debugging failures, monitoring progress

#### 3. Azure Operations Server (`mcp_servers/azure_ops.py`)
Manages Azure resources:
- `acr_login()` – Authenticate to Azure Container Registry
- `get_acr_login_server()` – Get ACR URL for image tagging
- `list_aks_clusters()` – View available AKS clusters
- `get_aks_credentials()` – Configure kubectl access
- `list_node_pools()` – View cluster node pools
- `scale_node_pool()` – Scale GPU/CPU pools up/down
- `upload_to_blob()` / `download_from_blob()` – Manage checkpoints in Blob Storage

**Use when**: Managing Azure resources, configuring clusters, handling storage

### Custom Skills (`claude_skills/training_workflows.py`)

Higher-level task orchestrations:

- **`prepare_and_submit_cpu_job()`** – End-to-end CPU training workflow:
  1. Get ACR login server
  2. Build CPU Docker image
  3. Push to ACR
  4. Submit Kubernetes job

- **`prepare_and_submit_gpu_job()`** – End-to-end GPU training workflow:
  1. Get ACR login server
  2. Build GPU Docker image
  3. Push to ACR
  4. Check GPU node availability
  5. Submit Kubernetes job

- **`monitor_training_job()`** – Get comprehensive job status (status, pods, logs)

- **`debug_failed_job()`** – Collect diagnostics for root cause analysis

- **`setup_gpu_nodepool()`** – Add GPU nodepool to cluster with Spot pricing

### Agent Routing Configuration (`claude_config/agent_routing.yaml`)

Defines task-to-agent mappings for automatic routing:

| Task Pattern | Assigned Agent | Examples |
|---|---|---|
| Docker/image/build | docker_agent | "Build CPU image", "Push to ACR", "Optimize Dockerfile" |
| kubectl/job/pod/k8s | k8s_agent | "Submit job", "Get logs", "Monitor training", "Debug pod" |
| azure/AKS/ACR/storage | azure_agent | "List clusters", "Scale nodepool", "Upload checkpoint", "Configure AKS" |
| train/pytorch/script/error | python_agent | "Fix training script", "Add dependency", "Debug training error" |

**Multi-agent workflows** for complex tasks:
- `prepare_and_deploy_cpu` – Orchestrates Docker → Azure → Kubernetes agents
- `prepare_and_deploy_gpu` – Includes GPU availability checks before deployment
- `debug_training_failure` – Coordinates diagnostics across all agents

## Dependency Management with `uv`

This project uses `uv` for fast, reproducible Python package management. See **[UV_GUIDE.md](UV_GUIDE.md)** for detailed documentation.

### Quick reference:
```bash
# Local development
uv sync                    # Install all dependencies
uv sync --extra gpu       # Add GPU support locally
uv sync --no-dev          # Without dev tools (smaller)

# Add/remove packages
uv add package-name       # Add to dependencies
uv add --dev pytest       # Add to dev extras
uv remove package-name    # Remove package

# Docker builds
# Using `uv` in Dockerfile is 50-100x faster than pip
# See UV_GUIDE.md for example Dockerfiles
```

**Key files**:
- `pyproject.toml` – Centralized dependency declaration (replaces requirements_*.txt)
- `uv.lock` – Locked versions for reproducible builds (commit to git)
- `.venv/` – Virtual environment (created by `uv sync`)

## Using Agent Teams

### For a complete training workflow:
1. Ask "Prepare and submit a CPU training job" → Router dispatches to skills/agents
2. Skills orchestrate: Docker build → Azure ACR → Kubernetes submit
3. Each agent handles its specialization (faster, more reliable)

### For debugging:
1. Ask "Debug the failing GPU job" → Routes to debug skill
2. Skill coordinates K8s (get logs) + Python (analyze error) + Azure (check quota)
3. Comprehensive diagnostics without manual multi-step commands

### For infrastructure setup:
1. Ask "Add a GPU nodepool to the cluster" → Routes to azure_agent via skill
2. Agent handles ACR authentication, nodepool creation, taints/tolerations
3. Single coordinated action instead of multiple CLI calls
