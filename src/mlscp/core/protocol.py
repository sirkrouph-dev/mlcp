"""Minimal protocol stubs for MLSCP components used in tests and demos."""

from typing import Any, Dict, Optional


class AdvancedMLSCPAgent:
    def __init__(self, agent_id: str, name: Optional[str] = None, specialization: Optional[str] = None):
        self.agent_id = agent_id
        self.name = name or f"Advanced-{agent_id}"
        self.display_name = self.name  # Add display_name property
        self.specialization = specialization

    def _receive_message(self, message: Optional[Dict[str, Any]], parsed: Dict[str, Any]) -> Dict[str, Any]:
        # Very simple dispatch mimicking MLSCPAgent behavior
        op = parsed.get("operation", "")
        target = parsed.get("target", "")

        if op.startswith("F"):
            return {"status": "success", "message": f"Handled file op on {target}", "details": {"agent": self.name}}
        if op.startswith("V"):
            return {"status": "success", "message": f"Handled var op on {target}", "details": {"agent": self.name}}
        if op.startswith("M"):
            return {"status": "success", "message": f"Handled module op on {target}", "details": {"agent": self.name}}

        return {"status": "error", "message": f"Unsupported operation: {op}"}

    def handle_message(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle message - compatible with demo expectations"""
        try:
            # Parse the command from the message
            command = message[7:] if message.startswith("system:") else message

            # Simple parsing - just return success for demo
            return {"status": "success", "message": f"Agent {self.name} processed command", "command": command}
        except Exception as e:
            return {"status": "error", "message": str(e)}


class MLSCPProtocol:
    def __init__(self):
        pass
