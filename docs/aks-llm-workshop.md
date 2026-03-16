1. Printable workshop PDF content (copy into Word/LaTeX and export as PDF)

Title:  
Step‑by‑Step AKS + LLM Training Workshop
Cost‑Optimized Language Model Training on Azure Kubernetes Service

Audience:  
Engineers with Azure AI Fundamentals or equivalent

Duration:  
1 day (can be stretched to 2 days)
Module 1 – AKS Foundations for AI

Objectives:

    Understand why AKS is used for LLM workloads

    Learn basic AKS concepts relevant to AI

Key Topics:

    Kubernetes for AI/LLM workloads

    Node pools (CPU vs GPU)

    Spot vs on‑demand GPU nodes

    Storage options (Blob, Files, PVCs)

Lab 1 – Create a Minimal AKS Cluster (CPU‑Only)

    Create a 1‑node Standard_B2s AKS cluster

    Configure kubectl and test connectivity

    Deploy a simple container and verify logs

Module 2 – Containerizing AI Training

Objectives:

    Package a training script into a Docker image

    Push the image to Azure Container Registry (ACR)

Key Topics:

    Dockerfile best practices

    Lightweight base images

    Managing Python dependencies

Lab 2 – Containerize a PyTorch Training Script

    Implement a small PyTorch training script (MNIST/text)

    Build and tag a Docker image

    Push to ACR and run locally

Module 3 – Running Training Jobs on AKS (CPU)

Objectives:

    Run training as a Kubernetes Job

    Mount data from Azure Blob Storage

Key Topics:

    Jobs vs Deployments

    Resource requests/limits

    Volume mounts

Lab 3 – Run Training as a Kubernetes Job

    Create a Job YAML referencing your ACR image

    Mount a dataset from Blob Storage (via CSI or init container)

    View logs and verify training completion

Module 4 – GPU Node Pools and Spot Nodes

Objectives:

    Add a GPU node pool with Spot pricing

    Validate GPU availability in pods

Key Topics:

    GPU SKUs (e.g., Standard_NC4as_T4_v3)

    Spot node pools

    Taints, tolerations, and node selectors

Lab 4 – Add a GPU Node Pool

    Add a Spot GPU node pool

    Deploy a GPU test pod (nvidia‑smi)

    Scale GPU node pool up/down

Module 5 – LLM Fine‑Tuning with LoRA/QLoRA

Objectives:

    Run a small LLM fine‑tuning job on AKS

    Use PEFT to minimize GPU cost

Key Topics:

    PEFT, LoRA, QLoRA

    Checkpointing to Blob Storage

    Short‑run, small‑dataset fine‑tuning

Lab 5 – Run a QLoRA Fine‑Tune on AKS

    Use a small model (e.g., 7–8B)

    Use a tiny dataset (100–300 samples)

    Run a Job on the GPU node pool

    Save checkpoints to Blob Storage

Module 6 – Distributed Training Basics (CPU Simulation)

Objectives:

    Understand multi‑node training patterns

    Simulate DDP on CPU nodes

Key Topics:

    PyTorch DDP

    NCCL / communication backends

    Headless services

Lab 6 – Run a DDP Job on CPU Nodes

    Create a 2‑node CPU pool

    Run a toy DDP training script

    Verify multi‑pod coordination

Module 7 – Monitoring and Cost Control

Objectives:

    Monitor GPU utilization and job health

    Implement basic cost governance

Key Topics:

    Azure Monitor for containers

    Log Analytics

    Cost Management budgets and alerts

Lab 7 – Enable Monitoring and Cost Alerts

    Enable monitoring for AKS

    View GPU utilization during a job

    Create a cost alert on the resource group

Module 8 – Integrating AKS with Azure AI Foundry

Objectives:

    Use AKS as compute for Azure AI Foundry

    Orchestrate training and evaluation

Key Topics:

    Registering AKS as a compute target

    Submitting jobs from Foundry

    Tracking metrics and artifacts

Lab 8 – End‑to‑End Training from Azure AI Foundry

    Register AKS

    Trigger a fine‑tuning job

    Evaluate the trained model
