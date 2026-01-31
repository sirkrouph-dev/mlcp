#!/usr/bin/env python3
# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"""
Qwen2 Micro Agent for MLSCP Protocol Communication

This module implements micro agents that use Qwen2 0.5B model to generate
and interpret MLSCP commands for inter-agent communication.

Requires: ollama (pip install ollama)
"""

import asyncio
import json
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, TYPE_CHECKING

# Lazy import for ollama - only loaded when actually used
_ollama = None

def _get_ollama():
    """Lazy-load ollama module."""
    global _ollama
    if _ollama is None:
        try:
            import ollama
            _ollama = ollama
        except ImportError:
            raise ImportError(
                "Qwen2MicroAgent requires 'ollama' package. "
                "Install it with: pip install ollama\n"
                "Also ensure Ollama is running: https://ollama.ai"
            )
    return _ollama

from ..core.parser import MLSCPParser
from .communication import MLSCPAgent, Message


class Qwen2MicroAgent:
    """Micro agent using Qwen2 0.5B for MLSCP command generation and interpretation"""
    
    def __init__(self, agent_id: str, name: str, specialization: str, personality: str = "helpful"):
        self.agent_id = agent_id
        self.name = name
        self.specialization = specialization
        self.personality = personality
        self.parser = MLSCPParser()
        self.conversation_history: List[Dict[str, Any]] = []
        self.knowledge_base: Dict[str, Any] = {}
        
        # Initialize system prompt based on specialization
        self.system_prompt = self._create_system_prompt()
        
    def _create_system_prompt(self) -> str:
        """Create system prompt based on agent specialization"""
        base_prompt = f"""You are {self.name}, a {self.personality} AI agent specializing in {self.specialization}.

You communicate using MLSCP (Micro LLM Swarm Communication Protocol) commands.

MLSCP Command Format:
- File operations: F+ (create), F~ (modify), F- (delete), F? (query)
- Variable operations: V+ (set), V~ (update), V- (unset), V? (get)
- Module operations: M+ (load), M~ (configure), M- (unload), M? (status)
- Location syntax: > ln123 (line), > ln10-20 (range), > @ key=value

Examples:
- F+ config.json > + "{{\\"debug\\": true}}" - Create config file
- V? user_count > ? - Query user count variable
- M+ auth_module > @ config=secure - Load auth module

Always respond with valid MLSCP commands when asked to perform tasks.
Keep responses concise and focused on the task at hand.
"""
        
        if self.specialization == "file_manager":
            base_prompt += "\nYou excel at file operations, directory management, and data organization."
        elif self.specialization == "data_processor":
            base_prompt += "\nYou excel at data analysis, transformation, and computational tasks."
        elif self.specialization == "system_monitor":
            base_prompt += "\nYou excel at system monitoring, resource tracking, and performance analysis."
        
        return base_prompt
    
    async def generate_mlscp_command(self, task_description: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Generate MLSCP command for given task using Qwen2"""
        try:
            # Prepare prompt for Qwen2
            prompt = f"""Task: {task_description}

Generate ONLY a complete MLSCP command. Follow these strict rules:
1. Start with operation: F+/F~/F-/F? for files, V+/V~/V-/V? for variables, M+/M~/M-/M? for modules
2. Add target name (no spaces, use underscores)
3. Add location: > + "content" for adding, > ? for querying, > @ key=value for configuration
4. Use double quotes for content

Valid examples:
F+ config.json > + "{{\\"debug\\": true}}"
V+ user_count > + "42"
M+ auth_module > @ enabled=true
F? log_file.txt > ?

Your complete command:"""

            if context:
                prompt = f"Context: {json.dumps(context)}\n\n{prompt}"
            
            # Call Qwen2 via Ollama (lazy-loaded)
            response = _get_ollama().chat(
                model='qwen2.5:0.5b-instruct',
                messages=[
                    {'role': 'system', 'content': self.system_prompt},
                    {'role': 'user', 'content': prompt}
                ],
                options={
                    'temperature': 0.3,
                    'top_p': 0.8,
                    'num_predict': 100
                }
            )
            
            # Extract command from response
            command = response['message']['content'].strip()
            
            # Clean up the response - remove any explanatory text and extract just the command
            lines = command.split('\n')
            command_candidates = []
            
            for line in lines:
                line = line.strip()
                # Look for lines that start with valid MLSCP operations
                if any(line.startswith(op) for op in ['F+', 'F~', 'F-', 'F?', 'V+', 'V~', 'V-', 'V?', 'M+', 'M~', 'M-', 'M?']):
                    # Clean up common formatting issues
                    line = line.replace('F+/', 'F+ ')  # Fix slash issue
                    line = line.replace('V+/', 'V+ ')
                    line = line.replace('M+/', 'M+ ')
                    line = line.replace('F~/', 'F~ ')
                    line = line.replace('V~/', 'V~ ')
                    line = line.replace('M~/', 'M~ ')
                    
                    # Remove explanatory text after dash
                    line = line.split(' - ')[0]  
                    # Remove sentences after period
                    line = line.split('. ')[0]   
                    command_candidates.append(line)
            
            # Use the first valid command found, or fallback to original
            if command_candidates:
                command = command_candidates[0]
            else:
                # Try to extract from the full response using regex patterns
                import re
                pattern = r'([FVM][+~?-]\s*[^\s>]+\s*>\s*[^"]*"[^"]*"|\w[+~?-]\s*[^\s>]+\s*>\s*[?@][^"]*)'
                matches = re.findall(pattern, command)
                if matches:
                    command = matches[0]
            
            # Validate the command
            try:
                self.parser.parse(command)
                return command
            except Exception as parse_error:
                # If parsing fails, try to fix common issues or use fallback
                print(f"Warning: Generated command failed validation ({parse_error}), using fallback")
                return self._generate_fallback_command(task_description)
                
        except Exception as e:
            # Fallback to simple command generation
            print(f"Warning: Qwen2 generation failed ({e}), using fallback")
            return self._generate_fallback_command(task_description)
    
    def _fix_command_syntax(self, command: str, error: str) -> str:
        """Attempt to fix common MLSCP syntax errors"""
        # Common fixes for malformed commands
        if "missing action" in error.lower():
            if '>' not in command:
                command += ' > ?'
        
        if "unclosed quote" in error.lower():
            if command.count('"') % 2 != 0:
                command += '"'
        
        return command
    
    def _generate_fallback_command(self, task_description: str) -> str:
        """Generate simple fallback command when AI generation fails"""
        task_lower = task_description.lower()
        
        if "create" in task_lower or "add" in task_lower:
            if "file" in task_lower or "log" in task_lower:
                if "config" in task_lower:
                    return 'F+ config.json > + "{\\"debug\\": true}"'
                elif "log" in task_lower:
                    return 'F+ app.log > + "Application started"'
                elif "analytics" in task_lower or "data" in task_lower:
                    return 'F+ data.json > + "{\\"processed\\": true}"'
                else:
                    return 'F+ temp.txt > + "content"'
            return 'V+ temp_var > + "value"'
        elif "query" in task_lower or "check" in task_lower or "get" in task_lower:
            if "file" in task_lower or "log" in task_lower:
                return 'F? app.log > ?'
            return 'V? status > ?'
        elif "update" in task_lower or "modify" in task_lower:
            if "file" in task_lower:
                return 'F~ app.log > ln1 + "updated content"'
            return 'V~ temp_var > ~ "new_value"'
        elif "monitor" in task_lower:
            # If the task mentions a file abbreviation (e.g., contains a slash), use F? for file query
            import re
            file_abbrev_match = re.search(r'\b[a-z]/[a-z]', task_description)
            if file_abbrev_match or "file" in task_lower or "test" in task_lower:
                # Extract abbreviation or fallback to generic
                words = task_description.split()
                abbrev = next((w for w in words if '/' in w and len(w) <= 10), "test_file")
                return f'F? {abbrev} > ?'
            if "performance" in task_lower:
                return 'M+ performance_monitor > @ enabled=true'
            return 'M+ system_monitor > @ config=default'
        elif "process" in task_lower:
            if "data" in task_lower or "analytics" in task_lower:
                return 'V+ data_processed > + "{\\"status\\": \\"complete\\"}"'
            return 'V+ processed > + "true"'
        else:
            return 'V? system_status > ?'
    
    async def interpret_mlscp_response(self, command: str, response: Dict[str, Any]) -> str:
        """Interpret MLSCP response using Qwen2"""
        try:
            prompt = f"""MLSCP Command: {command}
Response: {json.dumps(response)}

Interpret this response in natural language. What happened? Was it successful?
Keep the interpretation brief and clear.

Interpretation:"""
            
            # Call Qwen2 for interpretation (lazy-loaded)
            result = _get_ollama().chat(
                model='qwen2.5:0.5b-instruct',
                messages=[
                    {'role': 'system', 'content': self.system_prompt},
                    {'role': 'user', 'content': prompt}
                ],
                options={
                    'temperature': 0.2,
                    'num_predict': 150
                }
            )
            
            return result['message']['content'].strip()
            
        except Exception as e:
            # Fallback interpretation
            print(f"Warning: Response interpretation failed ({e}), using fallback")
            if response.get('status') == 'success':
                return f"Successfully executed command: {command}"
            else:
                return f"Command failed: {response.get('error', 'Unknown error')}"
    
    async def communicate_with_agent(self, other_agent: 'Qwen2MicroAgent', task: str) -> Dict[str, Any]:
        """Communicate with another agent to accomplish a task"""
        conversation_log = []
        
        try:
            # Generate initial command
            print(f"🤖 {self.name}: Generating command for task '{task}'")
            command = await self.generate_mlscp_command(task)
            print(f"📤 {self.name} -> {other_agent.name}: {command}")
            
            # Send command to other agent
            response = await other_agent.receive_command(command, sender=self.name)
            
            # Log the interaction
            interaction = {
                'timestamp': datetime.now().isoformat(),
                'sender': self.name,
                'receiver': other_agent.name,
                'command': command,
                'response': response,
                'task': task
            }
            conversation_log.append(interaction)
            
            # Interpret the response
            interpretation = await self.interpret_mlscp_response(command, response)
            print(f"📥 {self.name}: {interpretation}")
            
            return {
                'success': response.get('status') in ['success', 'partial'],
                'conversation_log': conversation_log,
                'final_interpretation': interpretation,
                'command_sent': command,
                'response_received': response
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'conversation_log': conversation_log
            }
    
    async def receive_command(self, command: str, sender: str) -> Dict[str, Any]:
        """Receive and process MLSCP command from another agent"""
        try:
            # Parse the command
            parsed = self.parser.parse(command)
            
            # Simulate processing based on specialization
            if self.specialization == "file_manager" and parsed['operation'].startswith('F'):
                return self._handle_file_operation(parsed)
            elif self.specialization == "data_processor" and parsed['operation'].startswith('V'):
                return self._handle_variable_operation(parsed)
            elif self.specialization == "system_monitor" and parsed['operation'].startswith('M'):
                return self._handle_module_operation(parsed)
            else:
                # Cross-specialization handling
                return self._handle_generic_operation(parsed)
                
        except Exception as e:
            return {
                'status': 'error',
                'error': f'Failed to process command: {str(e)}',
                'command': command,
                'agent': self.name
            }
    
    def _handle_file_operation(self, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Handle file operations for file manager agent"""
        op = parsed['operation']
        target = parsed['target']
        
        if op == 'F+':
            return {
                'status': 'success',
                'message': f'Created file {target}',
                'agent': self.name,
                'operation': 'file_create'
            }
        elif op == 'F?':
            return {
                'status': 'success',
                'message': f'File {target} exists and is accessible',
                'agent': self.name,
                'operation': 'file_query',
                'size': '1.2KB',
                'modified': datetime.now().isoformat()
            }
        elif op == 'F~':
            return {
                'status': 'success',
                'message': f'Modified file {target}',
                'agent': self.name,
                'operation': 'file_modify'
            }
        else:
            return {
                'status': 'success',
                'message': f'Processed file operation {op} on {target}',
                'agent': self.name
            }
    
    def _handle_variable_operation(self, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Handle variable operations for data processor agent"""
        op = parsed['operation']
        target = parsed['target']
        
        if op == 'V+':
            return {
                'status': 'success',
                'message': f'Set variable {target}',
                'agent': self.name,
                'operation': 'variable_set'
            }
        elif op == 'V?':
            return {
                'status': 'success',
                'message': f'Variable {target} value retrieved',
                'agent': self.name,
                'operation': 'variable_query',
                'value': 'sample_data',
                'type': 'string'
            }
        else:
            return {
                'status': 'success',
                'message': f'Processed variable operation {op} on {target}',
                'agent': self.name
            }
    
    def _handle_module_operation(self, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Handle module operations for system monitor agent"""
        op = parsed['operation']
        target = parsed['target']
        
        if op == 'M+':
            return {
                'status': 'success',
                'message': f'Loaded module {target}',
                'agent': self.name,
                'operation': 'module_load'
            }
        elif op == 'M?':
            return {
                'status': 'success',
                'message': f'Module {target} status retrieved',
                'agent': self.name,
                'operation': 'module_status',
                'status_detail': 'running',
                'uptime': '2h 15m'
            }
        else:
            return {
                'status': 'success',
                'message': f'Processed module operation {op} on {target}',
                'agent': self.name
            }
    
    def _handle_generic_operation(self, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """Handle operations outside agent's specialization"""
        return {
            'status': 'partial',
            'message': f'Handled {parsed["operation"]} on {parsed["target"]} (outside specialization)',
            'agent': self.name,
            'note': f'Forwarding to {self.specialization} specialist recommended'
        }


class AgentCommunicationDemo:
    """Demonstration of agent-to-agent communication using MLSCP"""
    
    def __init__(self):
        # Create specialized agents
        self.file_agent = Qwen2MicroAgent(
            "file_001", 
            "FileBot", 
            "file_manager", 
            "efficient and organized"
        )
        
        self.data_agent = Qwen2MicroAgent(
            "data_001", 
            "DataBot", 
            "data_processor", 
            "analytical and precise"
        )
        
        self.monitor_agent = Qwen2MicroAgent(
            "monitor_001", 
            "MonitorBot", 
            "system_monitor", 
            "vigilant and reliable"
        )
        
        self.agents = [self.file_agent, self.data_agent, self.monitor_agent]
    
    async def run_collaboration_demo(self):
        """Run comprehensive agent collaboration demonstration"""
        print("🚀 Starting Qwen2 Micro Agent MLSCP Communication Demo")
        print("=" * 60)
        
        scenarios = [
            {
                'name': '📁 File Management Collaboration',
                'task': 'Create a configuration file for the system',
                'initiator': self.data_agent,
                'target': self.file_agent
            },
            {
                'name': '📊 Data Processing Request',
                'task': 'Process user analytics data and store results',
                'initiator': self.file_agent,
                'target': self.data_agent
            },
            {
                'name': '🖥️ System Monitoring Setup',
                'task': 'Set up monitoring for application performance',
                'initiator': self.data_agent,
                'target': self.monitor_agent
            },
            {
                'name': '🔄 Multi-Agent Chain',
                'task': 'Create log file, process it, then monitor it',
                'initiator': 'chain'
            }
        ]
        
        all_results = []
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"\n{scenario['name']} ({i}/{len(scenarios)})")
            print("-" * 40)
            
            if scenario.get('initiator') != 'chain':
                # Single pair communication
                result = await scenario['initiator'].communicate_with_agent(
                    scenario['target'], 
                    scenario['task']
                )
                all_results.append({
                    'scenario': scenario['name'],
                    'result': result
                })
            else:
                # Multi-agent chain communication
                chain_result = await self._run_agent_chain()
                all_results.append({
                    'scenario': scenario['name'],
                    'result': chain_result
                })
            
            # Small delay between scenarios
            await asyncio.sleep(1)
        
        # Generate summary report
        self._generate_demo_report(all_results)
    
    async def _run_agent_chain(self):
        """Run a chain of communications between multiple agents"""
        print("🔗 Running multi-agent chain communication...")
        
        chain_results = []
        
        # Step 1: FileBot creates a log file
        task1 = "Create application log file"
        result1 = await self.monitor_agent.communicate_with_agent(self.file_agent, task1)
        chain_results.append(result1)
        
        # Step 2: DataBot processes the log
        task2 = "Process log data for analytics"
        result2 = await self.file_agent.communicate_with_agent(self.data_agent, task2)
        chain_results.append(result2)
        
        # Step 3: MonitorBot sets up monitoring
        task3 = "Monitor log file for changes"
        result3 = await self.data_agent.communicate_with_agent(self.monitor_agent, task3)
        chain_results.append(result3)
        
        return {
            'chain_success': all(r['success'] for r in chain_results),
            'steps': chain_results,
            'total_steps': len(chain_results)
        }
    
    def _generate_demo_report(self, results: List[Dict[str, Any]]):
        """Generate summary report of the demonstration"""
        print("\n📋 DEMONSTRATION SUMMARY REPORT")
        print("=" * 60)
        
        total_scenarios = len(results)
        successful_scenarios = sum(1 for r in results if r['result'].get('success', r['result'].get('chain_success', False)))
        
        print(f"Total Scenarios: {total_scenarios}")
        print(f"Successful: {successful_scenarios}")
        print(f"Success Rate: {(successful_scenarios/total_scenarios)*100:.1f}%")
        
        print("\nDetailed Results:")
        for i, result in enumerate(results, 1):
            success = result['result'].get('success', result['result'].get('chain_success', False))
            status = "✅ SUCCESS" if success else "❌ FAILED"
            print(f"{i}. {result['scenario']}: {status}")
            
            if 'conversation_log' in result['result']:
                for log_entry in result['result']['conversation_log']:
                    print(f"   Command: {log_entry['command']}")
            elif 'steps' in result['result']:  # Chain scenario
                for j, step in enumerate(result['result']['steps'], 1):
                    if 'conversation_log' in step:
                        for log_entry in step['conversation_log']:
                            print(f"   Step {j} Command: {log_entry['command']}")
        
        # Save detailed report
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'demo_type': 'qwen2_mlscp_communication',
            'summary': {
                'total_scenarios': total_scenarios,
                'successful_scenarios': successful_scenarios,
                'success_rate': (successful_scenarios/total_scenarios)*100
            },
            'results': results
        }
        
        with open('qwen2_communication_demo_report.json', 'w') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n📄 Detailed report saved to: qwen2_communication_demo_report.json")


async def main():
    """Main entry point for the Qwen2 micro agent demo"""
    demo = AgentCommunicationDemo()
    await demo.run_collaboration_demo()


if __name__ == "__main__":
    asyncio.run(main())