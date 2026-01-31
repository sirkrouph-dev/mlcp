"""MLSCP Tools and utilities.

These may require optional dependencies (ollama) for some features.
"""

# Lazy imports to avoid breaking core functionality
def __getattr__(name: str):
    """Lazy loading for tool components."""
    if name == "MLSCPProtocolValidator":
        from .validator import MLSCPProtocolValidator
        return MLSCPProtocolValidator
    if name == "MLSCPBenchmark":
        from .benchmark import MLSCPBenchmark
        return MLSCPBenchmark
    if name == "cli":
        from .cli import cli
        return cli
    raise AttributeError(f"module 'mlscp.tools' has no attribute '{name}'")


__all__ = ["MLSCPProtocolValidator", "MLSCPBenchmark", "cli"]