"""Task-agnostic declarative policy and container runtime forensic compilers."""

from countertrace.forensics.k8s_policy import diff_k8s_and_container_policy

__all__ = ["diff_k8s_and_container_policy"]
