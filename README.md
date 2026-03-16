# aks-llm-playground

A hands-on playground for running cost-optimized language model training on Azure Kubernetes Service (AKS).

## What’s inside

- `src/` – training scripts (CPU, LLM, distributed)
- `docker/` – Dockerfiles for CPU and GPU images
- `k8s/` – Kubernetes manifests (Jobs, Deployments, storage, nodepools)
- `scripts/` – helper scripts for AKS, ACR, and job submission
- `docs/` – workshop-style documentation and lab guides

## Quick start

1. Build and push images:

   ```bash
   ./scripts/build_and_push.sh
   ```

2. Create AKS cluster:
  
   ```bash
   ./scripts/create_aks_cluster.sh
   ```

3. Submit a CPU training job:

   ```bash
   ./scripts/submit_job.sh k8s/jobs/job-train-cpu.yaml

   ```

4. Add GPU nodepool and run LLM fine-tune when ready:


   ```bash
   ./scripts/add_gpu_nodepool.sh
   ./scripts/submit_job.sh k8s/jobs/job-llm-finetune-gpu.yaml

   ```

---

### 🧾 `docs/README.md`

```markdown
# Documentation

This folder contains workshop-style documentation for the **aks-llm-playground**.

- `workshop.md` – printable / exportable workshop content
- `labs/` – step-by-step lab guides for each module

