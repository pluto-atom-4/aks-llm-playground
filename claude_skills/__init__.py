"""
Custom Claude Skills for AKS LLM Playground.

These are high-level task orchestrations built on top of the MCP servers.
They handle common workflows in the training pipeline:
- training_workflows: CPU and GPU training workflows, monitoring, debugging

Skills provide a simpler interface than raw MCP servers for common tasks.
"""

from .training_workflows import TrainingWorkflows

__all__ = [
    "TrainingWorkflows",
]
