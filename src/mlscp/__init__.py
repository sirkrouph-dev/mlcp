#!/usr/bin/env python3
# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"""
MLSCP (Micro LLM Swarm Communication Protocol)

A token-efficient command language designed for agent-to-agent communication.
Transforms natural language into compressed, structured commands while preserving semantic meaning.

Main Components:
- Core: Parser, grammar, and protocol definitions
- Agents: Communication agents and micro-agents  
- Tools: CLI, validators, benchmarks, and utilities
"""

__version__ = "0.1.0"
__author__ = "sirkrouph-dev"
__license__ = "MIT"

# Core imports
from .core.parser import MLSCPParser
from .core.protocol import MLSCPProtocol
from .core.grammar_parser import InvalidSyntaxError, ValidationError
from .core.vocabulary import MLSCPVocabulary

# Agent imports
from .agents.communication import MLSCPAgent, Message
from .agents.qwen_micro import Qwen2MicroAgent

# Tool imports
from .tools.validator import MLSCPProtocolValidator
from .tools.benchmark import MLSCPBenchmark
from .tools.cli import cli

__all__ = [
    # Core
    "MLSCPParser",
    "MLSCPProtocol",
    "MLSCPVocabulary",
    "InvalidSyntaxError",
    "ValidationError",
    
    # Agents
    "MLSCPAgent",
    "Message",
    "Qwen2MicroAgent",
    
    # Tools
    "MLSCPProtocolValidator",
    "MLSCPBenchmark",
    "cli",
    
    # Meta
    "__version__",
    "__author__",
    "__license__"
]