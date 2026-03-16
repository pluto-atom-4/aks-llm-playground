# Copilot Instructions for aks-llm-playground

This file provides guidance for AI assistants (Claude, Copilot, etc.) working in this repository.

## Quick Context

**aks-llm-playground** is a hands-on learning environment for cost-efficient language model training on Azure Kubernetes Service (AKS). It follows a **two-tier training architecture**: CPU-based MNIST training for quick validation, and GPU-accelerated LLM fine-tuning using QLoRA for cost optimization.

## Architecture

### Two Training Paths

```
src/cpu-training/train_cpu.py (PyTorch on MNIST)
  └→ docker/Dockerfile.cpu (python:3.10-slim)
     └→ k8s/jobs/job-train-cpu.yaml (1-2 CPU, 2-4 GB RAM)

src/llm-training/llm_finetune.py (HuggingFace Transformers + PEFT)
  └→ docker/Dockerfile.gpu (nvidia/cuda:12.1.0-runtime)
     └→ k8s/jobs/job-llm-finetune-gpu.yaml (1 GPU, 2-4 CPU, 16-24 GB RAM)
```

### Key Design Patterns

- **Environment Configuration**: GPU training uses `ENV` variables in Kubernetes manifests to parameterize model/dataset selection without rebuilding images
- **Resource Scheduling**: GPU jobs use `nodeSelector: agentpool: gpu` + `tolerations` to target GPU node pools
- **Container Optimization**: CPU image uses slim base; GPU image uses NVIDIA CUDA runtime with `--no-cache-dir` pip flag

## Build, Test, and Lint

### Dependency Management

The project uses `uv` (50-100x faster than pip) for all dependency management:

```bash
# Install all dependencies (core + GPU + dev tools)
uv sync --all-extras

# Install only core (no dev tools)
uv sync --no-dev

# Add new dependency
uv add package-name

# Add dev dependency
uv add --dev pytest
```

**Key files**:
- `pyproject.toml` – Single source of truth for dependencies (replaces requirements_*.txt)
- `uv.lock` – Locked versions for reproducible builds (commit to git)
- `.venv/` – Virtual environment (created by `uv sync`)

### Linting and Formatting

```bash
# Format code (100 char line limit)
black src/

# Lint (E, F, W rules)
ruff check src/

# Type checking
mypy src/
```

Tool configurations:
- `pyproject.toml` contains black, ruff, mypy settings
- Line length: 100 characters
- Target Python: 3.10+

### Testing

```bash
# Run all tests
pytest

# Run single test
pytest tests/test_specific.py::test_function

# Run with coverage
pytest --cov=src tests/
```

**Note**: No tests currently in the repo (tests/ directory doesn't exist yet). Tests should be added to `tests/` directory following pytest conventions.

### Local Script Testing

```bash
# CPU training (requires CPU only)
cd src/cpu-training
python train_cpu.py

# GPU training (requires CUDA)
cd src/llm-training
python llm_finetune.py
```

### Docker Image Building

```bash
# Build CPU image locally
docker build -f docker/Dockerfile.cpu -t mnist-train:cpu-v1 .

# Build GPU image locally
docker build -f docker/Dockerfile.gpu -t llm-finetune:gpu-v1 .

# Build and push to ACR (requires Azure login)
./scripts/build_and_push.sh <ACR_NAME>  # e.g., myacr
```

**Important**: Dockerfiles reference `pyproject.toml` and `uv.lock` for dependency installation. See `UV_GUIDE.md` for updated Dockerfile examples using `uv` (much faster than pip).

## Key Conventions

### Dependency Scope

- **Core dependencies** (`[dependencies]`): torch, torchvision, transformers, datasets, peft
- **Optional GPU** (`[project.optional-dependencies.gpu]`): accelerate, bitsandbytes
- **Optional dev** (`[project.optional-dependencies.dev]`): pytest, black, ruff, mypy
- **Optional Azure** (`[project.optional-dependencies.azure]`): azure-storage-blob

### Training Script Structure

- Scripts in `src/cpu-training/` and `src/llm-training/` are designed to run standalone or in containers
- GPU training uses environment variables: `MODEL_NAME`, `DATASET_NAME`, `OUTPUT_DIR` (set via K8s Job manifest)
- Models/datasets downloaded on first run (into container or persistent volume)

### Kubernetes Manifest Patterns

- CPU jobs: Modest resource requests, run on default node pools
- GPU jobs: Use `resources.requests.nvidia.com/gpu: 1`, `nodeSelector: agentpool: gpu`, and `tolerations` matching GPU pool taints
- Image tags follow format: `<ACR_LOGIN_SERVER>/image-name:type-version` (e.g., `myacr.azurecr.io/llm-finetune:gpu-v1`)

### Code Style

- Line length: 100 characters
- Python target: 3.10+
- Format with `black`, lint with `ruff`, type-check with `mypy`
- Comments only for non-obvious logic (not for every function)

## MCP Servers and Agent Workflows

This project includes specialized MCP servers for extended capabilities:

### Available MCP Servers

- **Docker Operations** (`mcp_servers/docker_ops.py`): Build/push images, inspect containers
- **Kubernetes Operations** (`mcp_servers/k8s_ops.py`): Submit jobs, get logs, check GPU availability
- **Azure Operations** (`mcp_servers/azure_ops.py`): ACR login, AKS credentials, node pool scaling, Blob Storage

### Custom Skills

High-level workflows in `claude_skills/training_workflows.py`:
- `prepare_and_submit_cpu_job()` – Build, push, submit CPU job end-to-end
- `prepare_and_submit_gpu_job()` – Build, push, check GPU, submit GPU job
- `monitor_training_job()` – Get comprehensive job status and logs
- `debug_failed_job()` – Collect diagnostics
- `setup_gpu_nodepool()` – Add GPU nodepool with Spot pricing

### Agent Routing

Tasks are automatically routed to specialized agents:
- Docker/image tasks → `docker_agent`
- kubectl/job/pod tasks → `k8s_agent`
- Azure/AKS/ACR/storage tasks → `azure_agent`
- Training/script/error tasks → `python_agent`

See `claude_config/agent_routing.yaml` for complete routing rules.

## Important Notes

### Prerequisites for Kubernetes Operations

- AKS cluster must be running
- `kubectl` configured to access the cluster
- For GPU jobs: GPU nodepool must exist with proper taints/tolerations
- ACR credentials configured (may need imagePullSecrets in manifests)

### Cost Optimization

- GPU nodepool typically uses Spot VMs (configured via taints)
- QLoRA fine-tuning reduces GPU memory from 80GB to ~16GB for 7B models
- Favor short training runs and small datasets for cost control

### Missing Files (by Design)

Old structure referenced:
- `src/cpu-training/requirements_cpu.txt` ❌ (now in `pyproject.toml`)
- `src/llm-training/requirements_llm.txt` ❌ (now in `pyproject.toml`)

All dependencies now managed via `pyproject.toml` and `uv.lock`.

## Development Workflow

1. **Modify training script** (`src/cpu-training/train_cpu.py` or `src/llm-training/llm_finetune.py`)
2. **Update dependencies** in `pyproject.toml`, run `uv sync`
3. **Test locally** if possible (CPU training works on any machine)
4. **Build Docker image** locally: `docker build -f docker/Dockerfile.<type> -t <image-name> .`
5. **Push to ACR** via `./scripts/build_and_push.sh <ACR_NAME>`
6. **Update Kubernetes manifest** with new image tag if needed
7. **Submit job** via `./scripts/submit_job.sh k8s/jobs/job-*.yaml`
8. **Monitor** with `kubectl logs`, `kubectl describe job`, etc.

**For GPU changes**: Always verify scripts work locally before pushing to avoid expensive GPU job failures.

## References

- **Full project context**: `CLAUDE.md`
- **Package manager guide**: `UV_GUIDE.md`
- **Agent setup**: `AGENT_SETUP.md`
- **Agent routing config**: `claude_config/agent_routing.yaml`
- **Workshop documentation**: `docs/` folder
