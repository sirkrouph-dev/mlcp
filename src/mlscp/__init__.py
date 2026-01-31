#!/usr/bin/env python3
# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"""
MLSCP (Micro LLM Swarm Communication Protocol)

A token-efficient command language designed for agent-to-agent communication.
Transforms natural language into compressed, structured commands while preserving semantic meaning.

Main Components:
- Core: Parser, grammar, and protocol definitions
- Agents: Communication agents and micro-agents (requires optional dependencies)
- Tools: CLI, validators, benchmarks, and utilities

Quick Start:
    from mlscp import parse
    result = parse('F+ s/co > + "code"')
"""

__version__ = "0.1.0"
__author__ = "sirkrouph-dev"
__license__ = "MIT"

# Core imports - these should always work
from .core.parser import MLSCPParser
from .core.protocol import MLSCPProtocol
from .core.grammar_parser import InvalidSyntaxError, ValidationError
from .core.vocabulary import MLSCPVocabulary


# Convenience function for quick parsing
def parse(command: str, strict_mode: bool = True):
    """
    Parse an MLSCP command string into a structured dictionary.
    
    Args:
        command: MLSCP command string (e.g., 'F+ s/co > + "code"')
        strict_mode: If True, enforces strict ABNF compliance
        
    Returns:
        Dict with parsed command structure
        
    Example:
        >>> parse('F+ s/co > + "retry logic"')
        {'operation': 'F+', 'target': 's/co', 'action': {'content': 'retry logic'}}
    """
    return MLSCPParser(strict_mode=strict_mode).parse(command)


# Lazy imports for optional dependencies
# These are only loaded when explicitly accessed
def __getattr__(name: str):
    """Lazy loading for optional components that have heavy dependencies."""
    
    # Agent components (require ollama)
    if name == "MLSCPAgent":
        from .agents.communication import MLSCPAgent
        return MLSCPAgent
    if name == "Message":
        from .agents.communication import Message
        return Message
    if name == "Qwen2MicroAgent":
        from .agents.qwen_micro import Qwen2MicroAgent
        return Qwen2MicroAgent
    
    # Tool components
    if name == "MLSCPProtocolValidator":
        from .tools.validator import MLSCPProtocolValidator
        return MLSCPProtocolValidator
    if name == "MLSCPBenchmark":
        from .tools.benchmark import MLSCPBenchmark
        return MLSCPBenchmark
    if name == "cli":
        from .tools.cli import cli
        return cli
    
    raise AttributeError(f"module 'mlscp' has no attribute '{name}'")


__all__ = [
    # Core (always available)
    "MLSCPParser",
    "MLSCPProtocol",
    "MLSCPVocabulary",
    "InvalidSyntaxError",
    "ValidationError",
    "parse",
    
    # Agents (lazy-loaded, require ollama)
    "MLSCPAgent",
    "Message",
    "Qwen2MicroAgent",
    
    # Tools (lazy-loaded)
    "MLSCPProtocolValidator",
    "MLSCPBenchmark",
    "cli",
    
    # Meta
    "__version__",
    "__author__",
    "__license__",
]