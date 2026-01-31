"""MLSCP Agent components.

These require optional dependencies (ollama) to be installed.
Use lazy imports to avoid breaking core functionality.
"""

# Lazy imports - only load when explicitly accessed
def __getattr__(name: str):
    """Lazy loading for agent components."""
    if name == "MLSCPAgent":
        from .communication import MLSCPAgent
        return MLSCPAgent
    if name == "Message":
        from .communication import Message
        return Message
    if name == "Qwen2MicroAgent":
        from .qwen_micro import Qwen2MicroAgent
        return Qwen2MicroAgent
    raise AttributeError(f"module 'mlscp.agents' has no attribute '{name}'")


__all__ = ["MLSCPAgent", "Message", "Qwen2MicroAgent"]