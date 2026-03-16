"""
MCP Server for Docker operations (build, push, run).
Provides tools for containerization workflows in the AKS LLM Playground.
"""

import subprocess
import json
import os
from typing import Optional


class DockerOpsServer:
    """Handles Docker build, push, and image management."""

    @staticmethod
    def build_image(
        dockerfile_path: str,
        tag: str,
        context: str = ".",
        build_args: Optional[dict] = None,
    ) -> dict:
        """Build a Docker image."""
        cmd = ["docker", "build", "-f", dockerfile_path, "-t", tag, context]

        if build_args:
            for key, value in build_args.items():
                cmd.extend(["--build-arg", f"{key}={value}"])

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return {"success": True, "message": f"Image built: {tag}", "output": result.stdout}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def push_image(image_tag: str, registry: Optional[str] = None) -> dict:
        """Push Docker image to registry (ACR, Docker Hub, etc.)."""
        full_tag = f"{registry}/{image_tag}" if registry else image_tag

        try:
            result = subprocess.run(
                ["docker", "push", full_tag], capture_output=True, text=True, check=True
            )
            return {"success": True, "message": f"Image pushed: {full_tag}", "output": result.stdout}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def list_images(filter_tag: Optional[str] = None) -> dict:
        """List Docker images, optionally filtered by tag."""
        cmd = ["docker", "images", "--format", "{{json .}}"]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            images = [json.loads(line) for line in result.stdout.strip().split("\n") if line]

            if filter_tag:
                images = [img for img in images if filter_tag in img.get("Repository", "")]

            return {"success": True, "images": images}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}

    @staticmethod
    def get_image_details(image_id: str) -> dict:
        """Get detailed information about an image."""
        try:
            result = subprocess.run(
                ["docker", "inspect", image_id], capture_output=True, text=True, check=True
            )
            details = json.loads(result.stdout)[0]
            return {
                "success": True,
                "id": details.get("Id"),
                "created": details.get("Created"),
                "size": details.get("Size"),
                "architecture": details.get("Architecture"),
                "os": details.get("Os"),
            }
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": e.stderr}
