"""Minimal protocol stubs for MLSCP components used in tests and demos."""

from typing import Dict, Any


class AdvancedMLSCPAgent:
    def __init__(self, agent_id: str, name: str = None):
        self.agent_id = agent_id
        self.name = name or f"Advanced-{agent_id}"


class MLSCPProtocol:
    def __init__(self):
        pass
