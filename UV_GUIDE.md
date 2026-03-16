# UV Package Manager Guide for aks-llm-playground

## What is `uv`?

`uv` is an extremely fast Python package installer and resolver written in Rust. It's a drop-in replacement for `pip` and `pip-tools` that is **50-100x faster** than pip. It's becoming the standard package manager in modern Python projects.

### Key advantages:
- ⚡ **Speed**: Installs packages 50-100x faster than pip
- 🔒 **Lock files**: Creates reproducible builds with `uv.lock`
- 📦 **Unified dependency management**: Works with `pyproject.toml` and `requirements.txt`
- 🐳 **Docker-friendly**: Fast layer caching, minimal image bloat
- 🛡️ **Safety**: Validates all dependencies before installation

## Installation

### On your local machine:
```bash
# macOS (Homebrew)
brew install uv

# Linux/Ubuntu
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or via pip (slower, but works)
pip install uv

# Verify installation
uv --version
```

## Local Development Setup

### 1. Create a virtual environment
```bash
# Using uv (faster)
uv venv

# Or with Python's venv (slower)
python -m venv .venv
```

### 2. Install all dependencies
```bash
# Install all dependencies (CPU + GPU + dev tools)
uv sync

# Install only core dependencies (no dev tools)
uv sync --no-dev

# Install core + GPU support (for machines with CUDA)
uv sync --extra gpu

# Install everything (core + GPU + Azure + dev)
uv sync --all-extras
```

### 3. Activate virtual environment
```bash
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows
```

### 4. Run training scripts
```bash
# CPU training
cd src/cpu-training
python train_cpu.py

# GPU training (requires CUDA)
cd src/llm-training
python llm_finetune.py
```

## How `uv` Works with `pyproject.toml`

### Project metadata
```toml
[project]
name = "aks-llm-playground"
version = "0.1.0"
dependencies = [
    "torch>=2.0.0",
    "transformers>=4.30.0",
    # ... more dependencies
]
```

The `dependencies` list is the **minimum set of packages needed to run** the training scripts.

### Optional extras
```toml
[project.optional-dependencies]
gpu = [
    "accelerate>=0.20.0",
    "bitsandbytes>=0.39.0",  # 4-bit quantization
]
dev = [
    "pytest>=7.3.0",
    "black>=23.0.0",
]
```

These let you install **optional packages on demand**:
- Use `--extra gpu` if you're running GPU training locally
- Use `--extra dev` if you're developing/testing

### Lock file (`uv.lock`)
When you run `uv sync`, it creates a `uv.lock` file that **pins exact versions** of all packages:
- ✅ Ensures reproducible builds (same versions everywhere)
- ✅ Speeds up subsequent installations (no resolver needed)
- ✅ Safe for Docker builds (deterministic)

**Important**: Commit `uv.lock` to git! This ensures all developers and CI/CD systems use the same package versions.

## Using `uv` in Docker

### Modern approach (Recommended for this project)

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install uv
RUN pip install uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies using uv (much faster than pip!)
RUN uv sync --frozen --no-dev

# Copy application code
COPY src/cpu-training ./

# Run
CMD [".venv/bin/python", "train_cpu.py"]
```

### Why this approach?

1. **Two-stage caching**: Dependencies cache separately from code
   - Change code → rebuild only app layer (seconds)
   - Change dependencies → rebuild both layers (minutes)

2. **Deterministic builds**: `uv.lock` ensures exact same versions everywhere
   - Eliminates "works on my machine" problems
   - Safe for production

3. **Speed**: `uv` is orders of magnitude faster than pip
   - Fewer Docker layer rebuilds
   - Faster CI/CD pipelines

## Updating Dockerfiles for `uv`

### Current Dockerfile.cpu:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY src/cpu-training/requirements_cpu.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/cpu-training/train_cpu.py /app/train_cpu.py

CMD ["python", "train_cpu.py"]
```

### Updated with `uv`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install uv and git
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install uv

# Copy only dependency files first (for layer caching)
COPY pyproject.toml uv.lock ./

# Install dependencies using uv (deterministic, fast)
# --frozen: use lock file as-is (don't update dependencies)
# --no-dev: don't install dev tools (smaller image)
RUN uv sync --frozen --no-dev

# Copy application code
COPY src/cpu-training/train_cpu.py /app/

# Run using the .venv Python
CMD [".venv/bin/python", "train_cpu.py"]
```

### Updated Dockerfile.gpu:
```dockerfile
FROM nvidia/cuda:12.1.0-runtime-ubuntu22.04

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip git \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies with GPU support
# --extra gpu: include GPU-specific packages (accelerate, bitsandbytes)
RUN uv sync --frozen --no-dev --extra gpu

RUN ln -s /usr/bin/python3 /usr/bin/python

# Copy application code
COPY src/llm-training/llm_finetune.py /app/

ENV HF_HOME=/app/hf_cache

# Use .venv Python
CMD [".venv/bin/python", "llm_finetune.py"]
```

## Benefits Comparison

### Old approach (pip + requirements.txt):
```
Build time: ~3 minutes (pip resolver is slow)
Image size: 2.5 GB
Reproducibility: ❌ (different versions on different machines)
Layer cache hits: Low (requirements_cpu.txt vs requirements_llm.txt)
```

### New approach (uv + pyproject.toml + uv.lock):
```
Build time: ~30 seconds (uv is 50-100x faster)
Image size: 2.5 GB (same, but built faster)
Reproducibility: ✅ (exact versions pinned in uv.lock)
Layer cache hits: Higher (single pyproject.toml for both paths)
```

## Workflow with `uv`

### 1. Local development
```bash
# Install dependencies
uv sync

# Activate environment
source .venv/bin/activate

# Modify training script
vim src/cpu-training/train_cpu.py

# Run locally
python src/cpu-training/train_cpu.py
```

### 2. If you add a new dependency
```bash
# Modify pyproject.toml (add to dependencies or extras)
vim pyproject.toml

# Update lock file and environment
uv sync

# Test locally
python src/cpu-training/train_cpu.py
```

### 3. Build and deploy
```bash
# Commit lock file
git add pyproject.toml uv.lock
git commit -m "Add new dependency"

# Build Docker image (uv is fast!)
docker build -f docker/Dockerfile.cpu -t myacr.azurecr.io/mnist-train:v2 .

# Push and deploy
docker push myacr.azurecr.io/mnist-train:v2
./scripts/submit_job.sh k8s/jobs/job-train-cpu.yaml
```

## Common Commands

```bash
# Sync dependencies (update .venv based on pyproject.toml)
uv sync

# Sync with frozen lock file (reproducible, no updating)
uv sync --frozen

# Sync without dev dependencies (smaller, faster)
uv sync --no-dev

# Sync with GPU support
uv sync --extra gpu

# Sync everything
uv sync --all-extras

# Add a new dependency
uv add torch  # adds to dependencies
uv add --dev pytest  # adds to dev extras

# Remove a dependency
uv remove torch

# Show dependency tree
uv tree

# Check for security vulnerabilities
uv pip audit

# Export requirements.txt format (if needed for compatibility)
uv export --format requirements-txt > requirements.txt
```

## Lock File Management

### First time setup
```bash
# Create lock file
uv sync

# Commit it
git add uv.lock pyproject.toml
git commit -m "Initial dependency setup"
```

### Updating dependencies
```bash
# Update to latest compatible versions
uv sync --upgrade

# Update specific package
uv add --upgrade torch

# Regenerate lock file
git add uv.lock
git commit -m "Update dependencies"
```

## Production Considerations

1. **Always use `--frozen` in Docker**: Ensures exact versions
2. **Commit `uv.lock` to git**: Enables reproducible builds
3. **Use `--no-dev` in production Dockerfiles**: Smaller image size
4. **Monitor security advisories**: Run `uv pip audit` regularly
5. **Version pinning**: Use minimum version constraints (>=X.Y.Z) in pyproject.toml

## Troubleshooting

### Issue: `ModuleNotFoundError` after syncing
```bash
# Ensure you're using the .venv Python
which python  # Should show /path/to/project/.venv/bin/python

# Or activate explicitly
source .venv/bin/activate
```

### Issue: Dependencies not updating
```bash
# Force recreate lock file
rm uv.lock
uv sync

# Or use --upgrade
uv sync --upgrade
```

### Issue: Docker build fails with "ModuleNotFoundError"
```dockerfile
# Make sure you're using .venv Python, not system python
CMD [".venv/bin/python", "script.py"]  # ✅ Correct
CMD ["python", "script.py"]  # ❌ Wrong (uses system Python, no .venv)
```

## Next Steps

1. ✅ Review the unified `pyproject.toml` (created in repo)
2. ⏭️ Update Dockerfiles to use `uv` (see examples above)
3. ⏭️ Create `uv.lock` file by running `uv sync`
4. ⏭️ Commit `pyproject.toml` and `uv.lock` to git
5. ⏭️ Update `scripts/build_and_push.sh` if needed for new image naming
