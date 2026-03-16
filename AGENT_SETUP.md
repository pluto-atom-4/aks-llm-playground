# Agent Teams Setup & Configuration

This guide explains how to set up and use the specialized agent teams for the AKS LLM Playground.

## Overview

The project includes four specialized agents that coordinate through MCP servers and custom skills:

```
┌─────────────────────────────────────────────────────────────┐
│                    Claude Code                               │
│  (Main AI interface for task routing and orchestration)      │
└────────────────┬──────────────────────────────────────────────┘
                 │
    ┌────────────┼────────────┬──────────────┐
    │            │            │              │
    ▼            ▼            ▼              ▼
┌────────┐  ┌────────┐  ┌─────────┐  ┌──────────┐
│ Docker │  │  K8s   │  │ Azure   │  │ Python   │
│ Agent  │  │ Agent  │  │ Agent   │  │ Agent    │
└────┬───┘  └───┬────┘  └────┬────┘  └──────┬───┘
     │          │            │              │
     ▼          ▼            ▼              ▼
┌────────────┐  ┌──────────┐  ┌────────┐  ┌──────────┐
│ Docker MCP │  │ K8s MCP  │  │ Azure  │  │ Python   │
│ Server     │  │ Server   │  │ MCP    │  │ Tools    │
└────────────┘  └──────────┘  └────────┘  └──────────┘
     │              │            │              │
     ▼              ▼            ▼              ▼
  docker      kubectl         az cli       pytest,
  build       apply          login        python,
  push        logs           storage      IDE
```

## Architecture

### Agents

1. **Docker Agent** (`docker_agent`)
   - Specializes in container operations
   - Uses `DockerOpsServer` MCP
   - Handles: build, push, optimize, credentials

2. **Kubernetes Agent** (`k8s_agent`)
   - Specializes in job orchestration
   - Uses `K8sOpsServer` MCP
   - Handles: job submission, monitoring, debugging, resource checks

3. **Azure Agent** (`azure_agent`)
   - Specializes in Azure infrastructure
   - Uses `AzureOpsServer` MCP
   - Handles: AKS/ACR/storage management, authentication, scaling

4. **Python Agent** (`python_agent`)
   - Specializes in training code
   - Uses Python development tools
   - Handles: script modifications, debugging, dependency management

### MCP Servers

MCP (Model Context Protocol) servers provide tools that agents use:

- **docker_ops.py** – Docker image building and registry operations
- **k8s_ops.py** – Kubernetes job management and monitoring
- **azure_ops.py** – Azure resource and storage operations

### Custom Skills

Skills are higher-level workflows that coordinate multiple agents:

- **prepare_and_submit_cpu_job()** – Build image → Push to ACR → Submit K8s job
- **prepare_and_submit_gpu_job()** – Build image → Check GPU → Push → Submit
- **monitor_training_job()** – Get comprehensive job status
- **debug_failed_job()** – Collect diagnostics from all agents
- **setup_gpu_nodepool()** – Add GPU resources to cluster

### Agent Routing

The routing configuration (`claude_config/agent_routing.yaml`) maps tasks to agents:

```yaml
routing:
  - task_pattern: "(build|Dockerfile|image)"    → docker_agent
  - task_pattern: "(kubectl|job|pod|k8s)"       → k8s_agent
  - task_pattern: "(azure|AKS|ACR|storage)"     → azure_agent
  - task_pattern: "(train|pytorch|script)"      → python_agent
```

## Setup Instructions

### 1. Install Python dependencies

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment with all dependencies
uv sync --all-extras
```

### 2. Activate the environment

```bash
source .venv/bin/activate
```

### 3. Configure MCP servers in Claude

Claude Code can integrate with MCP servers. There are two approaches:

#### Option A: Using Claude's Settings (Recommended for Claude Desktop)

1. Open Claude settings (⚙️ icon)
2. Go to "Features" → "Claude Code"
3. Under "MCP Servers", add:

```json
{
  "mcpServers": {
    "docker-ops": {
      "command": "python",
      "args": ["-m", "mcp_servers.docker_ops"],
      "env": {}
    },
    "k8s-ops": {
      "command": "python",
      "args": ["-m", "mcp_servers.k8s_ops"],
      "env": {}
    },
    "azure-ops": {
      "command": "python",
      "args": ["-m", "mcp_servers.azure_ops"],
      "env": {}
    }
  }
}
```

#### Option B: Direct Python usage in Claude Code

Claude Code can directly import and use the MCP servers:

```python
from mcp_servers import DockerOpsServer, K8sOpsServer, AzureOpsServer
from claude_skills import TrainingWorkflows

# Build and push Docker image
result = DockerOpsServer.build_image("docker/Dockerfile.cpu", "myimage:v1")

# Submit Kubernetes job
result = K8sOpsServer.apply_manifest("k8s/jobs/job-train-cpu.yaml")

# Use a high-level skill
workflow = TrainingWorkflows.prepare_and_submit_cpu_job("myacr", "my-rg")
```

### 4. Configure Azure credentials

```bash
# Login to Azure
az login

# Set default subscription (if needed)
az account set --subscription "YOUR_SUBSCRIPTION_ID"

# Verify access
az aks list --resource-group YOUR_RESOURCE_GROUP
```

### 5. Configure Kubernetes access

```bash
# Get AKS credentials
az aks get-credentials \
  --resource-group YOUR_RESOURCE_GROUP \
  --name YOUR_CLUSTER_NAME

# Verify kubectl access
kubectl get nodes
```

## Using Agent Teams

### Example 1: Deploy CPU Training Job

**You ask Claude:**
> "Prepare and submit a CPU training job to the AKS cluster. Use the mnist-train image in myacr."

**Claude routes the task:**
1. Router recognizes pattern → "prepare_and_deploy_cpu" workflow
2. Dispatches to **Docker Agent**:
   - Builds Dockerfile.cpu
   - Tags with ACR server URL
3. Dispatches to **Azure Agent**:
   - Gets ACR login server URL
4. Dispatches to **Docker Agent**:
   - Pushes image to ACR
5. Dispatches to **K8s Agent**:
   - Applies job manifest to cluster

**Result:** One request, multi-agent coordination, complete training pipeline deployed.

### Example 2: Debug Failed GPU Job

**You ask Claude:**
> "The GPU training job 'llm-finetune-gpu' is stuck. Debug it and tell me what's wrong."

**Claude routes the task:**
1. Router recognizes pattern → "debug_training_failure" workflow
2. Dispatches to **K8s Agent**:
   - Gets job status
   - Retrieves pod logs
   - Checks node availability
   - Lists recent events
3. Dispatches to **Python Agent**:
   - Analyzes error messages in logs
   - Identifies likely causes
4. Dispatches to **Azure Agent**:
   - Checks GPU quota and availability
   - Verifies ACR pull permissions

**Result:** Comprehensive diagnostics instead of manual multi-step commands.

### Example 3: Add GPU Nodepool

**You ask Claude:**
> "Add a GPU nodepool with Spot VMs to support GPU training. Use Standard_NC4as_T4_v3 instances."

**Claude routes the task:**
1. Router recognizes pattern → "setup_gpu_nodepool" skill
2. Dispatches to **Azure Agent**:
   - Creates GPU nodepool with Spot pricing
   - Configures taints/tolerations
   - Sets node labels

**Result:** Single command creates infrastructure ready for GPU jobs.

### Example 4: Modify Training Script

**You ask Claude:**
> "Update train_cpu.py to use batch size 128 instead of 64 and add learning rate warmup. Then rebuild the Docker image and submit to AKS."

**Claude routes the task:**
1. Router recognizes "train" + "script" → **Python Agent**
   - Modifies train_cpu.py
   - Tests locally if possible
   - Updates pyproject.toml if needed
2. Router recognizes "Dockerfile" + "build" → **Docker Agent**
   - Builds updated CPU image
   - Pushes to ACR
3. Router recognizes "kubectl" + "submit" → **K8s Agent**
   - Submits updated job

**Result:** Code changes flow through entire pipeline with coordination.

## Command Examples

### Using agents directly in Claude Code

```bash
# List Docker images
python -c "from mcp_servers import DockerOpsServer; \
           print(DockerOpsServer.list_images('mnist'))"

# Check AKS clusters
python -c "from mcp_servers import AzureOpsServer; \
           result = AzureOpsServer.list_aks_clusters('my-rg'); \
           print(result)"

# Get job status
python -c "from mcp_servers import K8sOpsServer; \
           result = K8sOpsServer.get_jobs('default', 'mnist-train'); \
           print(result)"

# Use a complete workflow
python -c "from claude_skills import TrainingWorkflows; \
           w = TrainingWorkflows.monitor_training_job('llm-finetune'); \
           for cmd in w['commands']: print(cmd)"
```

### Through Claude natural language

Simply ask Claude in plain English:

- "Build and push the GPU training image to my ACR"
- "Check how many nodes have GPUs available"
- "Deploy the CPU training job and monitor its progress"
- "Debug the failed job and suggest fixes"
- "Scale down the GPU nodepool to save costs"
- "Add a new dependency (bitsandbytes) to the project"

Claude will automatically:
1. Parse your request
2. Route to appropriate agent(s)
3. Coordinate multi-agent workflows
4. Return structured results

## Testing Agent Setup

### Quick smoke test

```bash
# Test Docker operations
python -c "
from mcp_servers import DockerOpsServer
result = DockerOpsServer.list_images()
print('✓ Docker agent working' if result['success'] else '✗ Docker agent failed')
"

# Test Kubernetes operations
python -c "
from mcp_servers import K8sOpsServer
result = K8sOpsServer.get_jobs()
print('✓ K8s agent working' if result['success'] else '✗ K8s agent failed')
"

# Test Azure operations
python -c "
from mcp_servers import AzureOpsServer
result = AzureOpsServer.list_aks_clusters('my-rg')
print('✓ Azure agent working' if result['success'] else '✗ Azure agent failed')
"

# Test skills
python -c "
from claude_skills import TrainingWorkflows
workflow = TrainingWorkflows.prepare_and_submit_cpu_job('myacr', 'my-rg')
print(f'✓ Skills working: {workflow[\"total_steps\"]} steps in workflow')
"
```

### Full integration test

```bash
# 1. Build CPU image (Docker agent)
docker build -f docker/Dockerfile.cpu -t testimage:v1 .

# 2. Get AKS credentials (Azure agent)
az aks get-credentials --resource-group my-rg --name my-cluster

# 3. Submit test job (K8s agent)
kubectl apply -f k8s/jobs/job-train-cpu.yaml

# 4. Monitor job (K8s agent)
kubectl get jobs
kubectl logs -l job-name=mnist-train-cpu --tail=20

# If all succeed → agent teams are fully functional
```

## Troubleshooting

### MCP server not found
```bash
# Ensure you're in the right directory and venv is activated
pwd  # Should be /path/to/aks-llm-playground
source .venv/bin/activate
python -m mcp_servers.docker_ops
```

### kubectl commands fail
```bash
# Check cluster credentials are configured
kubectl config current-context
kubectl get nodes

# If not configured:
az aks get-credentials --resource-group RG --name CLUSTER
```

### Azure CLI not found
```bash
# Install Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | bash

# Or via package manager
brew install azure-cli  # macOS
apt install azure-cli    # Linux
```

### Docker daemon not running
```bash
# Start Docker daemon
docker daemon  # Or use Docker Desktop app
```

## Configuration Files Reference

- **pyproject.toml** – Project metadata and dependencies
- **uv.lock** – Locked dependency versions (commit to git)
- **claude_config/agent_routing.yaml** – Task-to-agent routing rules
- **mcp_servers/** – MCP server implementations
- **claude_skills/** – High-level workflow skills
- **UV_GUIDE.md** – Detailed uv package manager guide

## Next Steps

1. ✅ Review this setup guide
2. ✅ Install dependencies: `uv sync --all-extras`
3. ✅ Configure Azure and Kubernetes access
4. ✅ Test agent setup with smoke tests above
5. ⏭️ Use agents for training workflows
6. ⏭️ Extend agents for custom workflows

## Additional Resources

- [Claude Code Documentation](https://claude.ai/code)
- [MCP (Model Context Protocol) Spec](https://modelcontextprotocol.io)
- [UV Package Manager Guide](./UV_GUIDE.md)
- [Agent Routing Configuration](./claude_config/agent_routing.yaml)
