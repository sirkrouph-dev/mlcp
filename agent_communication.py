"# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"#!/usr/bin/env python3
"""
Simple Agent-to-Agent Communication using MLSCP Protocol

This module implements basic agent communication where agents can exchange
MLSCP commands and responses using the validated grammar.
"""

import json
import time
import uuid
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from optimized_parser_phase1 import OptimizedMLSCPParser
from mlscp_grammar_parser import InvalidSyntaxError, ValidationError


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
    
    def __init__(self, agent_id: str, name: str = None):
        self.agent_id = agent_id
        self.name = name or f"Agent-{agent_id}"
        self.parser = OptimizedMLSCPParser()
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
            message.error = f"Invalid command: {str(e)}"
        except Exception as e:
            message.error = f"Processing error: {str(e)}"
        
        # Log the conversation
        self.conversation_log.append(message)
        receiver.conversation_log.append(message)
        
        return message
    
    def _receive_message(self, message: Message, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Handle received message and generate response"""
        operation = parsed.get("operation", "")
        
        if operation in self.message_handlers:
            return self.message_handlers[operation](parsed, message)
        else:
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
        else:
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
        print(f"\n=== Conversation History for {self.name} ===")
        for i, msg in enumerate(self.conversation_log, 1):
            print(f"\n{i}. Message ID: {msg.id}")
            print(f"   From: {msg.sender} → To: {msg.receiver}")
            print(f"   Command: {msg.command}")
            if msg.response:
                print(f"   Response: {msg.response.get('status', 'N/A')} - {msg.response.get('message', '')}")
            if msg.error:
                print(f"   Error: {msg.error}")
            print(f"   Time: {time.strftime('%H:%M:%S', time.localtime(msg.timestamp))}")


def demo_agent_conversation():
    """Demonstrate agent-to-agent communication"""
    print("🤖 MLSCP Agent-to-Agent Communication Demo")
    print("=" * 50)
    
    # Create two agents
    agent_alpha = MLSCPAgent("alpha", "CodeBot Alpha")
    agent_beta = MLSCPAgent("beta", "DataBot Beta")
    
    print(f"\n📡 Created agents: {agent_alpha.name} & {agent_beta.name}")
    
    # Conversation 1: Alpha asks Beta to add a function
    print(f"\n1️⃣  {agent_alpha.name} → {agent_beta.name}: Add function to utils")
    msg1 = agent_alpha.send_command(agent_beta, 'F+ utils.py > + "def helper(): pass"')
    print(f"   Response: {msg1.response['status']} - {msg1.response['message']}")
    
    # Conversation 2: Beta queries Alpha about a variable
    print(f"\n2️⃣  {agent_beta.name} → {agent_alpha.name}: Query database config")
    msg2 = agent_beta.send_command(agent_alpha, 'V? db/cfg > ?')
    if msg2.response:
        print(f"   Response: {msg2.response['status']} - {msg2.response['message']}")
    elif msg2.error:
        print(f"   Error: {msg2.error}")
    
    # Conversation 3: Alpha modifies a file with location
    print(f"\n3️⃣  {agent_alpha.name} → {agent_beta.name}: Modify specific line")
    msg3 = agent_alpha.send_command(agent_beta, 'F~ s/co > ln47 ~ "new_value"')
    if msg3.response:
        print(f"   Response: {msg3.response['status']} - {msg3.response['message']}")
    elif msg3.error:
        print(f"   Error: {msg3.error}")
    
    # Conversation 4: Beta queries module information
    print(f"\n4️⃣  {agent_beta.name} → {agent_alpha.name}: Query module info")
    msg4 = agent_beta.send_command(agent_alpha, 'M? auth/mod > ?')
    if msg4.response:
        print(f"   Response: {msg4.response['status']} - {msg4.response['message']}")
    elif msg4.error:
        print(f"   Error: {msg4.error}")
    
    # Conversation 5: Error case - invalid syntax
    print(f"\n5️⃣  {agent_alpha.name} → {agent_beta.name}: Invalid command (error demo)")
    msg5 = agent_alpha.send_command(agent_beta, 'INVALID COMMAND')
    if msg5.error:
        print(f"   Error: {msg5.error}")
    elif msg5.response:
        print(f"   Unexpected response: {msg5.response}")
    
    # Show conversation histories
    agent_alpha.print_conversation_history()
    agent_beta.print_conversation_history()
    
    # Summary
    print(f"\n📊 CONVERSATION SUMMARY")
    print(f"   Total messages sent: {len(agent_alpha.conversation_log)}")
    print(f"   Successful responses: {sum(1 for msg in agent_alpha.conversation_log if msg.response and msg.response.get('status') == 'success')}")
    print(f"   Errors encountered: {sum(1 for msg in agent_alpha.conversation_log if msg.error)}")
    
    return agent_alpha, agent_beta


if __name__ == "__main__":
    # Run the demo
    alpha, beta = demo_agent_conversation()

