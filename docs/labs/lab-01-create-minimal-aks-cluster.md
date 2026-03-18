# Lab 1: Create a Minimal AKS Cluster (CPU-Only)

## Overview

In this lab, you will create a cost-effective AKS cluster with a single CPU node, configure kubectl for access, and deploy a simple test container to verify the setup works end-to-end.

**Time Estimate:** 15–20 minutes  
**Cost:** ~$0.15/hour for a Standard_B2s VM

---

## Prerequisites

Before starting, ensure you have:

- **Azure subscription** with active credits or pay-as-you-go enabled
- **Azure CLI** installed (`az --version` to check)
- **kubectl** installed (`kubectl version --client` to check)
- **Bash shell** (Linux, macOS, or WSL on Windows)
- Resource group already created (or permission to create one)

### Quick Setup Check

```bash
# Verify Azure CLI is installed
az --version

# Verify kubectl is installed
kubectl version --client

# List your Azure subscriptions
az account list --output table
```

---

## Step 1: Set Environment Variables

Create environment variables to streamline commands and avoid typos. Replace placeholder values with your own.

```bash
# Set your Azure subscription ID
export AZURE_SUBSCRIPTION_ID="your-subscription-id"

# Set your Azure region (e.g., eastus, westus2, canadacentral)
export AZURE_REGION="eastus"

# Set resource group name (will be created if it doesn't exist)
export RESOURCE_GROUP="rg-aks-llm-lab"

# Set AKS cluster name (must be lowercase, alphanumeric + hyphens)
export AKS_CLUSTER_NAME="aks-llm-lab-cpu"

# Set the VM SKU (Standard_B2s is a small, cost-effective SKU)
export VM_SKU="Standard_B2s"

# Number of nodes
export NODE_COUNT="1"
```

**Example:**
```bash
export AZURE_SUBSCRIPTION_ID="a1b2c3d4-e5f6-7890-abcd-ef1234567890"
export AZURE_REGION="eastus"
export RESOURCE_GROUP="rg-aks-llm-demo"
export AKS_CLUSTER_NAME="aks-llm-demo-cpu"
export VM_SKU="Standard_B2s"
export NODE_COUNT="1"
```

---

## Step 2: Authenticate to Azure

Log in to your Azure account and set the active subscription.

```bash
# Authenticate interactively
az login

# Set the active subscription
az account set --subscription $AZURE_SUBSCRIPTION_ID

# Verify the subscription
az account show --output table
```

---

## Step 3: Create a Resource Group

Create a resource group to organize all resources for this lab.

```bash
# Create the resource group
az group create \
  --name $RESOURCE_GROUP \
  --location $AZURE_REGION

# Verify it was created
az group show --name $RESOURCE_GROUP --output table
```

---

## Step 4: Create the AKS Cluster

Create a minimal AKS cluster with a single CPU node. This step takes 5–10 minutes.

```bash
# Create the AKS cluster
az aks create \
  --resource-group $RESOURCE_GROUP \
  --name $AKS_CLUSTER_NAME \
  --location $AZURE_REGION \
  --node-count $NODE_COUNT \
  --vm-set-type VirtualMachineScaleSets \
  --node-vm-size $VM_SKU \
  --enable-managed-identity \
  --network-plugin azure \
  --network-policy azure \
  --no-ssh-key \
  --output table
```

**What each flag does:**
- `--node-count 1` – Single node for cost savings
- `--vm-set-type VirtualMachineScaleSets` – Modern VM management
- `--node-vm-size Standard_B2s` – Small, cost-effective VM
- `--enable-managed-identity` – Simplified authentication
- `--network-plugin azure` – Native Azure networking (better performance)
- `--network-policy azure` – Network policies for security
- `--no-ssh-key` – Skip SSH key generation (we'll use managed identity)

**Expected Output:**
```
Name                 Location    ResourceGroup       KubernetesVersion    
-------------------  ----------  ------------------  -------------------  
aks-llm-lab-cpu      eastus      rg-aks-llm-lab      1.27.x
```

---

## Step 5: Get Cluster Credentials

Configure kubectl to connect to your new cluster.

```bash
# Get cluster credentials
az aks get-credentials \
  --resource-group $RESOURCE_GROUP \
  --name $AKS_CLUSTER_NAME \
  --overwrite-existing

# Verify kubectl can connect to the cluster
kubectl cluster-info
```

**Expected Output:**
```
Kubernetes control plane is running at https://aks-llm-lab-cpu.hcp.eastus.azmk8s.io:443
```

---

## Step 6: Verify Cluster Health

Check that nodes are healthy and the cluster is ready for workloads.

```bash
# List all nodes
kubectl get nodes

# Get detailed node info
kubectl describe nodes

# Check node capacity (CPU, memory, GPU)
kubectl get nodes -o wide
```

**Expected Output:**
```
NAME                       STATUS   ROLES   AGE    VERSION
aks-llm-lab-cpu-12345678   Ready    agent   5m     v1.27.x
```

---

## Step 7: Deploy a Test Job

Deploy a simple Kubernetes Job to verify the cluster can run workloads. (Note: This project uses Jobs for training, not Deployments.)

```bash
# Create a simple test job that echoes a message
cat > /tmp/test-job.yaml << EOF
apiVersion: batch/v1
kind: Job
metadata:
  name: test-echo-job
spec:
  template:
    spec:
      containers:
      - name: echo
        image: busybox:latest
        command: ["echo", "Hello from Kubernetes!"]
      restartPolicy: Never
  backoffLimit: 1
EOF

# Apply the job
kubectl apply -f /tmp/test-job.yaml

# Check job status
kubectl get jobs

# Wait for job to complete
kubectl wait --for=condition=complete job/test-echo-job --timeout=30s

# View job logs
kubectl logs -l job-name=test-echo-job
```

**Expected Output:**
```
NAME              COMPLETIONS   DURATION   AGE
test-echo-job     1/1           5s         10s

Hello from Kubernetes!
```

**Note:** This Job pattern is what you'll use for training workloads later (see CLAUDE.md and AGENT_SETUP.md for training job examples).

---

## Step 8: Clean Up Test Job

Clean up the test job to avoid unnecessary resource usage.

```bash
# Delete the test job
kubectl delete job test-echo-job

# Verify deletion
kubectl get jobs
```

---

## Step 9: Cleanup (Optional)

If you're done testing or want to avoid costs, delete the cluster and resource group.

```bash
# Delete the AKS cluster (takes 5–10 minutes)
az aks delete \
  --resource-group $RESOURCE_GROUP \
  --name $AKS_CLUSTER_NAME \
  --yes

# Delete the resource group
az group delete \
  --name $RESOURCE_GROUP \
  --yes
```

---

## Troubleshooting

### Issue: "Insufficient quota" error

**Solution:** Your subscription may not have quota for the VM SKU in your region. Try:
- Use a different region (e.g., `canadacentral` instead of `eastus`)
- Request quota increase via Azure Portal → Quotas
- Use a different SKU (e.g., `Standard_B2s` → `Standard_B1s`)

### Issue: `kubectl` shows "Unable to connect to the server"

**Solution:** Re-run the credentials fetch:
```bash
az aks get-credentials \
  --resource-group $RESOURCE_GROUP \
  --name $AKS_CLUSTER_NAME \
  --overwrite-existing
```

### Issue: Pod is in `Pending` state

**Solution:** Check if there are resource constraints:
```bash
kubectl describe pod <pod-name>
kubectl top nodes
```

### Issue: "No credentials in config"

**Solution:** Ensure your Azure login session is still active:
```bash
az account show
az login  # Re-authenticate if needed
```

---

## Next Steps

### Local Development Environment
Before proceeding to advanced topics, ensure you have the project's local environment set up. See **AGENT_SETUP.md** Step 1 for setting up Python dependencies with `uv`:

```bash
uv sync --all-extras
```

This installs:
- Core dependencies (PyTorch, HuggingFace, Kubernetes client)
- GPU support (if needed)
- Development tools (pytest, black, ruff, mypy)

### Advanced: Using Agent Teams
Instead of manual CLI commands, you can use Claude agent teams to automate infrastructure and training workflows:
- **See AGENT_SETUP.md** for configuration and usage examples
- Agents handle: cluster creation → Docker builds → ACR push → Kubernetes job submission
- Try: "Prepare and submit a CPU training job to the AKS cluster"

### When Ready for GPU Training
Lab-01 created a **CPU-only cluster**. To run GPU workloads (fine-tuning LLMs with QLoRA), you'll need to:

1. **Add a GPU node pool** to your AKS cluster:
   ```bash
   az aks nodepool add \
     --resource-group $RESOURCE_GROUP \
     --cluster-name $AKS_CLUSTER_NAME \
     --name gpupool \
     --node-vm-size Standard_NC4as_T4_v3 \
     --node-count 1 \
     --priority Spot \
     --eviction-policy Delete
   ```

2. Or use **Agent Teams** (recommended):
   - See AGENT_SETUP.md Example 3: "Add a GPU nodepool with Spot VMs"
   - Single request: "Add a GPU nodepool to support GPU training"

3. See **CLAUDE.md** lines 96-99 for GPU scheduling patterns (nodeSelector, tolerations)

### Project Architecture Overview
- **CLAUDE.md** – Full architecture, training pipelines, and design patterns
- **AGENT_SETUP.md** – Setting up agent teams and MCP servers
- **UV_GUIDE.md** – Package management with `uv`
- **docs/aks-llm-workshop.md** – 8-module workshop curriculum

---

## Key Concepts Recap

| Concept | Explanation |
|---------|-------------|
| **AKS Cluster** | Managed Kubernetes environment on Azure |
| **Node Pool** | Group of VMs running Kubernetes agents |
| **Pod** | Smallest deployable Kubernetes unit (contains containers) |
| **Job** | Kubernetes resource for running batch/training workloads |
| **kubectl** | CLI tool to interact with Kubernetes clusters |
| **Resource Group** | Azure container for related resources |
| **Spot VMs** | Lower-cost VMs that can be interrupted (good for training) |

---

## Reference Commands

```bash
# Check cluster status
kubectl get nodes
kubectl cluster-info

# Interact with jobs and pods
kubectl get jobs
kubectl get pods
kubectl describe job <job-name>
kubectl logs -l job-name=<job-name>

# Job management
kubectl delete job <job-name>
kubectl wait --for=condition=complete job/<job-name> --timeout=300s

# Port forwarding (for debugging)
kubectl port-forward pod/<pod-name> <local-port>:<container-port>
```

---

## Additional Resources

- [Azure Kubernetes Service (AKS) Documentation](https://learn.microsoft.com/en-us/azure/aks/)
- [kubectl Cheat Sheet](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)
- [Kubernetes Concepts Overview](https://kubernetes.io/docs/concepts/)

