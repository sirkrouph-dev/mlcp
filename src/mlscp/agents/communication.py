#!/usr/bin/env python3
# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"""
Simple Agent-to-Agent Communication using MLSCP Protocol

This module implements basic agent communication where agents can exchange
MLSCP commands and responses using the validated grammar.
"""

import time
import uuid
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, List, Optional

from ..core.grammar_parser import InvalidSyntaxError, ValidationError
from ..core.parser import MLSCPParser


@dataclass
class Message:
    """Represents a message between agents"""
    id: str
    sender: str
    receiver: str
    timestamp: float
    command: str
    response: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class MLSCPAgent:
    """A simple agent that can communicate using MLSCP protocol"""

    def __init__(self, agent_id: str, name: Optional[str] = None):
        self.agent_id = agent_id
        self.name = name or f"Agent-{agent_id}"
        self.parser = MLSCPParser()
        self.message_handlers: Dict[str, Callable] = {}
        self.conversation_log: List[Message] = []

        # Register default handlers
        self._register_default_handlers()

    def _register_default_handlers(self):
        """Register default message handlers for common operations"""
        self.message_handlers.update({
            "F+": self._handle_file_add,
            "F~": self._handle_file_modify,
            "F?": self._handle_file_query,
            "V+": self._handle_variable_add,
            "V~": self._handle_variable_modify,
            "V?": self._handle_variable_query,
            "L?": self._handle_line_query,
            "M?": self._handle_module_query,
        })

    def register_handler(self, operation: str, handler: Callable):
        """Register a custom message handler for specific operations"""
        self.message_handlers[operation] = handler

    def send_command(self, receiver: "MLSCPAgent", command: str) -> Message:
        """Send an MLSCP command to another agent"""
        message_id = str(uuid.uuid4())[:8]
        message = Message(
            id=message_id,
            sender=self.agent_id,
            receiver=receiver.agent_id,
            timestamp=time.time(),
            command=command
        )

        try:
            # Validate command syntax
            parsed = self.parser.parse(command)

            # Send to receiver and get response
            response = receiver._receive_message(message, parsed)
            message.response = response

        except (InvalidSyntaxError, ValidationError) as e:
            message.error = f"Invalid command: {e!s}"
        except Exception as e:
            message.error = f"Processing error: {e!s}"

        # Log the conversation
        self.conversation_log.append(message)
        receiver.conversation_log.append(message)

        return message

    def _receive_message(self, message: Message, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Handle received message and generate response"""
        operation = parsed.get("operation", "")

        if operation in self.message_handlers:
            return self.message_handlers[operation](parsed, message)
        return {"status": "error", "message": f"Unsupported operation: {operation}"}

    def _handle_file_add(self, parsed: Dict[str, Any], message: Message) -> Dict[str, Any]:
        """Handle file addition requests"""
        target = parsed.get("target", "")
        action = parsed.get("action", {})
        content = action.get("content", "")

        return {
            "status": "success",
            "message": f"Added content to file {target}",
            "details": {
                "target": target,
                "content_length": len(content),
                "agent": self.name
            }
        }

    def _handle_file_modify(self, parsed: Dict[str, Any], message: Message) -> Dict[str, Any]:
        """Handle file modification requests"""
        target = parsed.get("target", "")
        action = parsed.get("action", {})

        if "old_content" in action and "new_content" in action:
            return {
                "status": "success",
                "message": f"Modified file {target}",
                "details": {
                    "target": target,
                    "changed_from": action["old_content"],
                    "changed_to": action["new_content"],
                    "agent": self.name
                }
            }
        return {
            "status": "success",
            "message": f"Modified file {target}",
            "details": {"target": target, "agent": self.name}
        }

    def _handle_file_query(self, parsed: Dict[str, Any], message: Message) -> Dict[str, Any]:
        """Handle file query requests"""
        target = parsed.get("target", "")
        location = parsed.get("location", {})

        return {
            "status": "success",
            "message": f"Query result for file {target}",
            "details": {
                "target": target,
                "location": location,
                "content": f"// Mock content from {target}",
                "agent": self.name
            }
        }

    def _handle_variable_add(self, parsed: Dict[str, Any], message: Message) -> Dict[str, Any]:
        """Handle variable addition requests"""
        target = parsed.get("target", "")
        action = parsed.get("action", {})

        return {
            "status": "success",
            "message": f"Added variable {target}",
            "details": {
                "variable": target,
                "value": action.get("content", ""),
                "agent": self.name
            }
        }

    def _handle_variable_modify(self, parsed: Dict[str, Any], message: Message) -> Dict[str, Any]:
        """Handle variable modification requests"""
        target = parsed.get("target", "")

        return {
            "status": "success",
            "message": f"Modified variable {target}",
            "details": {"variable": target, "agent": self.name}
        }

    def _handle_variable_query(self, parsed: Dict[str, Any], message: Message) -> Dict[str, Any]:
        """Handle variable query requests"""
        target = parsed.get("target", "")

        return {
            "status": "success",
            "message": f"Variable {target} value",
            "details": {
                "variable": target,
                "value": f"mock_value_from_{self.agent_id}",
                "type": "string",
                "agent": self.name
            }
        }

    def _handle_line_query(self, parsed: Dict[str, Any], message: Message) -> Dict[str, Any]:
        """Handle line query requests"""
        target = parsed.get("target", "")
        location = parsed.get("location", {})

        return {
            "status": "success",
            "message": f"Line query for {target}",
            "details": {
                "target": target,
                "line": location.get("line", 1),
                "content": f"# Mock line content from {target}",
                "agent": self.name
            }
        }

    def _handle_module_query(self, parsed: Dict[str, Any], message: Message) -> Dict[str, Any]:
        """Handle module query requests"""
        target = parsed.get("target", "")

        return {
            "status": "success",
            "message": f"Module {target} information",
            "details": {
                "module": target,
                "exports": ["function1", "function2", "Class1"],
                "dependencies": ["dep1", "dep2"],
                "agent": self.name
            }
        }

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get the conversation history for this agent"""
        return [asdict(msg) for msg in self.conversation_log]

    def print_conversation_history(self):
        """Print a readable conversation history"""
        for _i, msg in enumerate(self.conversation_log, 1):
            if msg.response:
                pass
            if msg.error:
                pass


def demo_agent_conversation():
    """Demonstrate agent-to-agent communication"""

    # Create two agents
    agent_alpha = MLSCPAgent("alpha", "CodeBot Alpha")
    agent_beta = MLSCPAgent("beta", "DataBot Beta")


    # Conversation 1: Alpha asks Beta to add a function
    agent_alpha.send_command(agent_beta, 'F+ utils.py > + "def helper(): pass"')

    # Conversation 2: Beta queries Alpha about a variable
    msg2 = agent_beta.send_command(agent_alpha, "V? db/cfg > ?")
    if msg2.response or msg2.error:
        pass

    # Conversation 3: Alpha modifies a file with location
    msg3 = agent_alpha.send_command(agent_beta, 'F~ s/co > ln47 ~ "new_value"')
    if msg3.response or msg3.error:
        pass

    # Conversation 4: Beta queries module information
    msg4 = agent_beta.send_command(agent_alpha, "M? auth/mod > ?")
    if msg4.response or msg4.error:
        pass

    # Conversation 5: Error case - invalid syntax
    msg5 = agent_alpha.send_command(agent_beta, "INVALID COMMAND")
    if msg5.error or msg5.response:
        pass

    # Show conversation histories
    agent_alpha.print_conversation_history()
    agent_beta.print_conversation_history()

    # Summary

    return agent_alpha, agent_beta


if __name__ == "__main__":
    # Run the demo
    alpha, beta = demo_agent_conversation()

