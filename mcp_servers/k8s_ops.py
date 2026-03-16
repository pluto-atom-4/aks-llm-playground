"""
MCP Server for Kubernetes operations (job submission, monitoring, debugging).
Provides tools for AKS job management in the AKS LLM Playground.
"""

import subprocess
import json
import yaml
from typing import Optional, List


class K8sOpsServer:
    """Handles Kubernetes job submission, monitoring, and debugging."""

    @staticmethod
    def apply_manifest(manifest_path: str, namespace: str = "default") -> dict:
        """Apply a Kubernetes manifest (Job, Deployment, etc.)."""
        cmd = ["kubectl", "apply", "-f", manifest_path, "-n", namespace]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {
                "success": True,
                "message": f"Manifest applied: {manifest_path}",
                "output": result.stdout,
            }
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def get_jobs(namespace: str = "default", job_name: Optional[str] = None) -> dict:
        """List jobs in namespace, optionally filtered by name."""
        cmd = ["kubectl", "get", "jobs", "-n", namespace, "-o", "json"]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            jobs = json.loads(result.stdout).get("items", [])

            if job_name:
                jobs = [j for j in jobs if job_name in j["metadata"]["name"]]

            # Extract relevant info
            job_info = [
                {
                    "name": j["metadata"]["name"],
                    "status": j["status"],
                    "completions": j["spec"].get("completions", 1),
                    "parallelism": j["spec"].get("parallelism", 1),
                }
                for j in jobs
            ]

            return {"success": True, "jobs": job_info}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def get_pod_logs(pod_name: str, namespace: str = "default", tail: int = 100) -> dict:
        """Get logs from a pod."""
        cmd = ["kubectl", "logs", "-n", namespace, pod_name, f"--tail={tail}"]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {"success": True, "logs": result.stdout}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def describe_job(job_name: str, namespace: str = "default") -> dict:
        """Describe a job (status, events, etc.)."""
        cmd = ["kubectl", "describe", "job", "-n", namespace, job_name]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {"success": True, "description": result.stdout}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def get_pods_for_job(job_name: str, namespace: str = "default") -> dict:
        """Get pods associated with a job."""
        cmd = [
            "kubectl",
            "get",
            "pods",
            "-n",
            namespace,
            f"-l=job-name={job_name}",
            "-o",
            "json",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            pods = json.loads(result.stdout).get("items", [])

            pod_info = [
                {
                    "name": p["metadata"]["name"],
                    "status": p["status"].get("phase"),
                    "node": p["spec"].get("nodeName"),
                }
                for p in pods
            ]

            return {"success": True, "pods": pod_info}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def delete_job(job_name: str, namespace: str = "default") -> dict:
        """Delete a Kubernetes job."""
        cmd = ["kubectl", "delete", "job", "-n", namespace, job_name]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {"success": True, "message": f"Job deleted: {job_name}"}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def get_node_gpu_status(namespace: str = "default") -> dict:
        """Check GPU availability across nodes."""
        cmd = [
            "kubectl",
            "get",
            "nodes",
            "-o",
            'custom-columns=NAME:.metadata.name,GPU:.status.allocatable.nvidia\\.com/gpu',
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {"success": True, "gpu_status": result.stdout}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}
