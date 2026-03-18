1. # AKS + LLM Training Workshop Curriculum

**Status:** ✅ **Lab 1 Complete** | ⏳ **Labs 2-8 In Development**

**Printable Content:** Copy this document into Word/Google Docs and export as PDF for workshop materials.

---

## Workshop Overview

**Title:** Step‑by‑Step AKS + LLM Training Workshop  
**Subtitle:** Cost‑Optimized Language Model Training on Azure Kubernetes Service

**Audience:** Engineers with Azure AI Fundamentals or equivalent  
**Duration:** 1 day (can be stretched to 2 days)  
**Prerequisites:** See **AGENT_SETUP.md** for local environment setup

---

## Learning Path
## Module 1 – AKS Foundations for AI

**Status:** ✅ **Complete** – See `docs/labs/lab-01-create-minimal-aks-cluster.md`

### Objectives

- Understand why AKS is used for LLM workloads
- Learn basic AKS concepts relevant to AI

### Key Topics

- Kubernetes for AI/LLM workloads
- Node pools (CPU vs GPU)
- Spot vs on‑demand GPU nodes
- Storage options (Blob, Files, PVCs)

### Lab 1 – Create a Minimal AKS Cluster (CPU‑Only)

✅ **Available:** `docs/labs/lab-01-create-minimal-aks-cluster.md`

**Activities:**
- Create a 1‑node Standard_B2s AKS cluster
- Configure kubectl and test connectivity
- Deploy a simple Kubernetes Job and verify execution
- Learn when to add GPU capability

**Time:** 15-20 minutes  
**Cost:** ~$0.15/hour

**After Lab 1:**
- You have a working AKS cluster
- You understand cluster creation and kubectl basics
- Ready to containerize training scripts (Lab 2)
- Ready to add GPU capability (Lab 4)

---

## Module 2 – Containerizing AI Training

**Status:** ⏳ **In Development** – Lab file coming soon

### Objectives

- Package a training script into a Docker image
- Push the image to Azure Container Registry (ACR)

### Key Topics

- Dockerfile best practices
- Lightweight base images
- Managing Python dependencies with `uv` (see **UV_GUIDE.md**)

### Lab 2 – Containerize a PyTorch Training Script

⏳ **Planned:** Build on existing training scripts in `src/cpu-training/` and `src/llm-training/`

**Activities (planned):**
- Implement a small PyTorch training script (MNIST/text)
- Build and tag a Docker image
- Push to ACR and run locally
- Understand image optimization for cost

**Expected Duration:** 30-40 minutes

**Prerequisite:** Completion of Lab 1

---

## Module 3 – Running Training Jobs on AKS (CPU)

**Status:** ⏳ **In Development** – Lab file coming soon

### Objectives

- Run training as a Kubernetes Job
- Mount data from Azure Blob Storage

### Key Topics

- Jobs vs Deployments (see **CLAUDE.md** for patterns)
- Resource requests/limits
- Volume mounts and persistent storage

### Lab 3 – Run Training as a Kubernetes Job

⏳ **Planned:** Deploy CPU training to the cluster

**Activities (planned):**
- Create a Job YAML referencing your ACR image
- Mount a dataset from Blob Storage (via CSI or init container)
- View logs and verify training completion
- Monitor job resource usage

**Expected Duration:** 30-40 minutes

**Prerequisites:** Completion of Labs 1 & 2

---

## Module 4 – GPU Node Pools and Spot Nodes

**Status:** ⏳ **In Development** – Lab file coming soon

### Objectives

- Add a GPU node pool with Spot pricing
- Validate GPU availability in pods

### Key Topics

- GPU SKUs (e.g., Standard_NC4as_T4_v3)
- Spot node pools for cost optimization
- Taints, tolerations, and node selectors (see **CLAUDE.md** lines 96-99)

### Lab 4 – Add a GPU Node Pool

⏳ **Planned:** Extend Lab 1 cluster with GPU capability

**Activities (planned):**
- Add a Spot GPU node pool to the existing cluster
- Deploy a GPU test pod (nvidia‑smi)
- Scale GPU node pool up/down
- Understand cost implications

**Expected Duration:** 15-20 minutes

**Prerequisites:** Completion of Lab 1

**Alternative (Advanced):** Use Agent Teams to automate nodepool creation (see **AGENT_SETUP.md** Example 3, lines 224-236)

---

## Module 5 – LLM Fine‑Tuning with LoRA/QLoRA

**Status:** ⏳ **In Development** – Lab file coming soon

### Objectives

- Run a small LLM fine‑tuning job on AKS
- Use PEFT to minimize GPU cost

### Key Topics

- PEFT, LoRA, QLoRA (see **CLAUDE.md** lines 22-31 for architecture)
- Checkpointing to Blob Storage
- Short‑run, small‑dataset fine‑tuning for cost control

### Lab 5 – Run a QLoRA Fine‑Tune on AKS

⏳ **Planned:** Deploy LLM fine-tuning to GPU cluster

**Activities (planned):**
- Use a small model (e.g., 7–8B, like Mistral or Llama)
- Use a tiny dataset (100–300 samples)
- Run a Job on the GPU node pool
- Save checkpoints to Blob Storage
- Understand QLoRA memory optimization (80GB → 16GB)

**Expected Duration:** 45-60 minutes

**Prerequisites:** Completion of Labs 1, 2, 3, & 4

**Key Resource:** `src/llm-training/llm_finetune.py` (existing training script)

---

## Module 6 – Distributed Training Basics (CPU Simulation)

**Status:** ⏳ **In Development** – Lab file coming soon

### Objectives

- Understand multi‑node training patterns
- Simulate DDP (Distributed Data Parallel) on CPU nodes

### Key Topics

- PyTorch DDP communication patterns
- NCCL and communication backends
- Headless services for inter-pod networking
- Cost analysis: single-node GPU vs multi-node CPU

### Lab 6 – Run a DDP Job on CPU Nodes

⏳ **Planned:** Multi-node training simulation

**Activities (planned):**
- Create a 2‑node CPU pool (extend Lab 1)
- Run a toy DDP training script
- Verify multi‑pod coordination
- Debug inter-pod communication

**Expected Duration:** 40-50 minutes

**Prerequisites:** Completion of Labs 1, 2, & 3

---

## Module 7 – Monitoring and Cost Control

**Status:** ⏳ **In Development** – Lab file coming soon

### Objectives

- Monitor GPU utilization and job health
- Implement basic cost governance

### Key Topics

- Azure Monitor for containers
- Log Analytics and job diagnostics
- Cost Management budgets and alerts
- Real-time GPU utilization dashboards

### Lab 7 – Enable Monitoring and Cost Alerts

⏳ **Planned:** Production monitoring setup

**Activities (planned):**
- Enable monitoring for AKS cluster
- View GPU utilization metrics during a job
- Create a cost alert on the resource group
- Set up budget limits to prevent overspending

**Expected Duration:** 20-30 minutes

**Prerequisites:** Completion of Labs 1-5

---

## Module 8 – Integrating AKS with Azure AI Foundry

**Status:** ⏳ **In Development** – Lab file coming soon

### Objectives

- Use AKS as compute for Azure AI Foundry
- Orchestrate training and evaluation pipelines

### Key Topics

- Registering AKS as a compute target in Foundry
- Submitting jobs from Foundry UI
- Tracking metrics and artifacts
- Full MLOps integration

### Lab 8 – End‑to‑End Training from Azure AI Foundry

⏳ **Planned:** Enterprise AI platform integration

**Activities (planned):**
- Register your AKS cluster in Azure AI Foundry
- Trigger a fine‑tuning job from Foundry UI
- Evaluate the trained model
- Track artifacts and metrics
- Understand Foundry → AKS → Blob Storage flow

**Expected Duration:** 40-50 minutes

**Prerequisites:** Completion of Labs 1-5

---

## Quick Start (For Experienced Users)

If you're comfortable with Kubernetes and Docker:

1. **Lab 1:** ~15 minutes (cluster setup)
2. **Labs 2-5:** ~2-3 hours (training pipeline)
3. **Labs 6-8:** Optional advanced topics

**Total estimated time:** 1 day (intensive) or 2 days (with breaks)

---

## Using Agent Teams (Automation Alternative)

Instead of running manual CLI commands, you can use Claude agent teams to automate infrastructure and training workflows. See:

- **AGENT_SETUP.md** – Configuration and usage
- **CLAUDE.md** – Architecture overview
- Examples:
  - "Prepare and submit a CPU training job to AKS"
  - "Add a GPU nodepool with Spot VMs"
  - "Debug the failed training job"

---

## Documentation Reference

| Document | Purpose |
|----------|---------|
| **lab-01-create-minimal-aks-cluster.md** | ✅ Create and configure AKS cluster |
| **CLAUDE.md** | Architecture, training patterns, design concepts |
| **AGENT_SETUP.md** | Automation using agent teams and MCP servers |
| **UV_GUIDE.md** | Python dependency management with `uv` |
| **README.md** | Project overview and getting started |

---

## Contributing New Labs

Each lab should follow this structure:

1. **Prerequisites** – What learner needs to know/have
2. **Objectives** – What they'll learn
3. **Step-by-step instructions** – Clear, testable commands
4. **Expected output** – How to verify success
5. **Troubleshooting** – Common issues and fixes
6. **Next steps** – What comes after
7. **Time estimate** – How long it should take

Submit new labs as pull requests to `docs/labs/` directory.

---

## Feedback & Improvements

This workshop is evolving. If you find issues, missing content, or want to contribute:
- Report inconsistencies
- Suggest new lab topics
- Submit pull requests with improvements
- Provide timing estimates from real experience

---
