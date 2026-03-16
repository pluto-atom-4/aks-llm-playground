"""
Custom Claude skills for AKS LLM Playground workflows.
These are higher-level task orchestrations using MCP servers.
"""

import os
from typing import Optional, Dict, Any
from pathlib import Path


class TrainingWorkflows:
    """High-level workflows for training job management."""

    @staticmethod
    def prepare_and_submit_cpu_job(
        acr_name: str, acr_resource_group: str, k8s_namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        End-to-end workflow: build CPU image, push to ACR, submit job.

        Steps:
        1. Build CPU Docker image
        2. Push to ACR
        3. Update job manifest with ACR server
        4. Submit job to Kubernetes
        """
        steps = []

        # Step 1: Get ACR login server
        steps.append({
            "step": 1,
            "action": "Get ACR login server",
            "command": f"az acr show --name {acr_name} --query loginServer -o tsv",
        })

        # Step 2: Build image
        steps.append({
            "step": 2,
            "action": "Build CPU Docker image",
            "command": "docker build -f docker/Dockerfile.cpu -t <ACR_SERVER>/mnist-train:cpu-v1 .",
        })

        # Step 3: Push to ACR
        steps.append({
            "step": 3,
            "action": "Push image to ACR",
            "command": "docker push <ACR_SERVER>/mnist-train:cpu-v1",
        })

        # Step 4: Submit job
        steps.append({
            "step": 4,
            "action": "Submit Kubernetes job",
            "command": f"kubectl apply -f k8s/jobs/job-train-cpu.yaml -n {k8s_namespace}",
        })

        return {
            "workflow": "prepare_and_submit_cpu_job",
            "total_steps": len(steps),
            "steps": steps,
            "notes": "Replace <ACR_SERVER> in job manifest before step 4",
        }

    @staticmethod
    def prepare_and_submit_gpu_job(
        acr_name: str, acr_resource_group: str, k8s_namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        End-to-end workflow: build GPU image, push to ACR, submit job.

        Prerequisites:
        - GPU nodepool must exist in cluster
        - Sufficient GPU quota

        Steps:
        1. Get ACR login server
        2. Build GPU Docker image
        3. Push to ACR
        4. Update job manifest with ACR server
        5. Check GPU node availability
        6. Submit job to Kubernetes
        """
        steps = []

        # Step 1: Get ACR login server
        steps.append({
            "step": 1,
            "action": "Get ACR login server",
            "command": f"az acr show --name {acr_name} --query loginServer -o tsv",
        })

        # Step 2: Build image
        steps.append({
            "step": 2,
            "action": "Build GPU Docker image",
            "command": "docker build -f docker/Dockerfile.gpu -t <ACR_SERVER>/llm-finetune:gpu-v1 .",
        })

        # Step 3: Push to ACR
        steps.append({
            "step": 3,
            "action": "Push image to ACR",
            "command": "docker push <ACR_SERVER>/llm-finetune:gpu-v1",
        })

        # Step 4: Check GPU availability
        steps.append({
            "step": 4,
            "action": "Check GPU node availability",
            "command": "kubectl get nodes -o custom-columns=NAME:.metadata.name,GPU:.status.allocatable.nvidia\\.com/gpu",
        })

        # Step 5: Submit job
        steps.append({
            "step": 5,
            "action": "Submit Kubernetes job",
            "command": f"kubectl apply -f k8s/jobs/job-llm-finetune-gpu.yaml -n {k8s_namespace}",
        })

        return {
            "workflow": "prepare_and_submit_gpu_job",
            "total_steps": len(steps),
            "steps": steps,
            "prerequisites": ["GPU nodepool exists", "Sufficient GPU quota", "HuggingFace API access if needed"],
            "notes": "Replace <ACR_SERVER> in job manifest before step 5",
        }

    @staticmethod
    def monitor_training_job(job_name: str, k8s_namespace: str = "default") -> Dict[str, Any]:
        """
        Monitor a running training job.

        Steps:
        1. Get job status
        2. List associated pods
        3. Get pod logs
        4. Check for errors/completions
        """
        return {
            "workflow": "monitor_training_job",
            "job_name": job_name,
            "namespace": k8s_namespace,
            "commands": [
                f"kubectl get job {job_name} -n {k8s_namespace}",
                f"kubectl describe job {job_name} -n {k8s_namespace}",
                f"kubectl get pods -l job-name={job_name} -n {k8s_namespace}",
                f"kubectl logs -l job-name={job_name} -n {k8s_namespace} --tail=100",
            ],
        }

    @staticmethod
    def debug_failed_job(job_name: str, k8s_namespace: str = "default") -> Dict[str, Any]:
        """
        Debug a failed training job.

        Collects: job status, pod logs, events, resource availability.
        """
        return {
            "workflow": "debug_failed_job",
            "job_name": job_name,
            "namespace": k8s_namespace,
            "diagnostic_commands": [
                f"kubectl describe job {job_name} -n {k8s_namespace}",
                f"kubectl get pods -l job-name={job_name} -n {k8s_namespace} -o wide",
                f"kubectl get events -n {k8s_namespace} --sort-by='.lastTimestamp' | grep {job_name}",
                f"kubectl get nodes -o wide",
                f"kubectl top nodes",
                f"kubectl get pv,pvc -n {k8s_namespace}",
            ],
        }

    @staticmethod
    def setup_gpu_nodepool(
        cluster_name: str,
        resource_group: str,
        nodepool_name: str = "gpu",
        vm_size: str = "Standard_NC4as_T4_v3",
        node_count: int = 1,
        use_spot: bool = True,
    ) -> Dict[str, Any]:
        """
        Setup a GPU node pool in AKS cluster.

        Parameters:
        - vm_size: Azure VM SKU (e.g., Standard_NC4as_T4_v3 for T4)
        - use_spot: Use Spot VMs for cost savings
        """
        return {
            "workflow": "setup_gpu_nodepool",
            "parameters": {
                "cluster_name": cluster_name,
                "resource_group": resource_group,
                "nodepool_name": nodepool_name,
                "vm_size": vm_size,
                "node_count": node_count,
                "use_spot": use_spot,
            },
            "command": f"""az aks nodepool add \\
  --cluster-name {cluster_name} \\
  --resource-group {resource_group} \\
  --name {nodepool_name} \\
  --node-vm-size {vm_size} \\
  --node-count {node_count} \\
  {'--priority Spot' if use_spot else ''} \\
  --labels='workload=gpu' \\
  --taints='sku=gpu:NoSchedule'""",
            "notes": "Use Spot VMs for 50-90% cost savings. Add --spot-max-price if needed.",
        }
