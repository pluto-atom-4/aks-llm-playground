"""
MCP Servers for AKS LLM Playground.

This package contains Model Context Protocol (MCP) servers that provide
specialized tools for different aspects of the training workflow:
- docker_ops: Docker image building and registry operations
- k8s_ops: Kubernetes job management and debugging
- azure_ops: Azure resource management (AKS, ACR, storage)

To use these servers with Claude, configure them in your Claude settings
or use them directly as importable modules.
"""

from .docker_ops import DockerOpsServer
from .k8s_ops import K8sOpsServer
from .azure_ops import AzureOpsServer

__all__ = [
    "DockerOpsServer",
    "K8sOpsServer",
    "AzureOpsServer",
]
