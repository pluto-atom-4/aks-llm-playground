"""
MCP Server for Azure operations (ACR, AKS, storage).
Provides tools for Azure resource management in the AKS LLM Playground.
"""

import subprocess
import json
from typing import Optional


class AzureOpsServer:
    """Handles Azure resource operations (ACR, AKS, storage)."""

    @staticmethod
    def acr_login(registry_name: str) -> dict:
        """Login to Azure Container Registry."""
        cmd = ["az", "acr", "login", "--name", registry_name]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {"success": True, "message": f"Logged into ACR: {registry_name}"}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def get_acr_login_server(registry_name: str) -> dict:
        """Get ACR login server URL."""
        cmd = [
            "az",
            "acr",
            "show",
            "--name",
            registry_name,
            "--query",
            "loginServer",
            "-o",
            "tsv",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            login_server = result.stdout.strip()
            return {"success": True, "login_server": login_server}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def list_aks_clusters(resource_group: str) -> dict:
        """List AKS clusters in resource group."""
        cmd = ["az", "aks", "list", "--resource-group", resource_group, "-o", "json"]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            clusters = json.loads(result.stdout)
            cluster_info = [
                {"name": c["name"], "location": c["location"], "state": c.get("provisioningState")}
                for c in clusters
            ]
            return {"success": True, "clusters": cluster_info}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def get_aks_credentials(
        cluster_name: str, resource_group: str, overwrite: bool = False
    ) -> dict:
        """Get AKS cluster credentials for kubectl."""
        cmd = [
            "az",
            "aks",
            "get-credentials",
            "--resource-group",
            resource_group,
            "--name",
            cluster_name,
        ]

        if overwrite:
            cmd.append("--overwrite-existing")

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {
                "success": True,
                "message": f"Credentials configured for cluster: {cluster_name}",
            }
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def list_node_pools(cluster_name: str, resource_group: str) -> dict:
        """List node pools in AKS cluster."""
        cmd = [
            "az",
            "aks",
            "nodepool",
            "list",
            "--cluster-name",
            cluster_name,
            "--resource-group",
            resource_group,
            "-o",
            "json",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            pools = json.loads(result.stdout)
            pool_info = [
                {
                    "name": p["name"],
                    "vm_size": p.get("vmSize"),
                    "node_count": p.get("count"),
                    "mode": p.get("mode"),
                }
                for p in pools
            ]
            return {"success": True, "node_pools": pool_info}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def scale_node_pool(
        cluster_name: str, resource_group: str, nodepool_name: str, node_count: int
    ) -> dict:
        """Scale a node pool in AKS."""
        cmd = [
            "az",
            "aks",
            "nodepool",
            "scale",
            "--cluster-name",
            cluster_name,
            "--resource-group",
            resource_group,
            "--name",
            nodepool_name,
            "--node-count",
            str(node_count),
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {
                "success": True,
                "message": f"Scaled nodepool {nodepool_name} to {node_count} nodes",
            }
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def upload_to_blob(
        container_name: str, blob_path: str, file_path: str, account_name: Optional[str] = None
    ) -> dict:
        """Upload file to Azure Blob Storage."""
        cmd = ["az", "storage", "blob", "upload", "-c", container_name, "-n", blob_path, "-f", file_path]

        if account_name:
            cmd.extend(["--account-name", account_name])

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {"success": True, "message": f"Uploaded to {container_name}/{blob_path}"}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def download_from_blob(
        container_name: str, blob_path: str, file_path: str, account_name: Optional[str] = None
    ) -> dict:
        """Download file from Azure Blob Storage."""
        cmd = [
            "az",
            "storage",
            "blob",
            "download",
            "-c",
            container_name,
            "-n",
            blob_path,
            "-f",
            file_path,
        ]

        if account_name:
            cmd.extend(["--account-name", account_name])

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {"success": True, "message": f"Downloaded from {container_name}/{blob_path}"}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}
