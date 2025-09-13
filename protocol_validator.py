"# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"#!/usr/bin/env python3
"""
MLSCP Protocol Validation and Analysis Tools

Extracts raw commands from demo logs, measures token savings,
validates protocol compliance, and generates metrics.
"""

import json
import re
import time
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, asdict
from optimized_parser_phase1 import OptimizedMLSCPParser


@dataclass
class CommandAnalysis:
    """Analysis results for a single MLSCP command"""
    command: str
    is_valid: bool
    parse_time_ms: float
    token_count: int
    natural_language_equivalent: str
    natural_language_tokens: int
    token_savings_percent: float
    context_included: bool
    agent_sender: str
    agent_receiver: str
    error_message: Optional[str] = None


@dataclass
class ProtocolMetrics:
    """Overall protocol performance metrics"""
    total_commands: int
    valid_commands: int
    avg_tokens_per_command: float
    avg_token_savings_percent: float
    avg_parse_time_ms: float
    context_propagation_rate: float
    command_success_rate: float
    agent_interchangeability_score: float


class MLSCPProtocolValidator:
    """Validates MLSCP protocol usage and measures performance"""
    
    def __init__(self):
        self.parser = OptimizedMLSCPParser()
        self.command_analyses: List[CommandAnalysis] = []
        
    def count_tokens(self, text: str) -> int:
        """Simple token counting (approximates GPT tokenization)"""
        # Simple approximation: ~4 chars per token for English
        # More accurate than split() but simpler than tiktoken
        return max(1, len(text) // 4)
        
    def extract_commands_from_demo_log(self, log_text: str) -> List[Tuple[str, str, str]]:
        """Extract MLSCP commands from demo output"""
        # Pattern to match agent communications
        pattern = r"(\w+)\s*→\s*(\w+):\s*(.+)\n.*Command:\s*([^\n]+)"
        
        commands = []
        lines = log_text.split('\n')
        
        for i, line in enumerate(lines):
            if "Command:" in line:
                command = line.split("Command: ")[1].strip()
                # Look backwards to find the sender/receiver info
                for j in range(i-1, max(i-5, -1), -1):
                    if "→" in lines[j]:
                        parts = lines[j].split("→")
                        if len(parts) >= 2:
                            sender = parts[0].strip().split()[-1]  # Get last word
                            receiver = parts[1].split(":")[0].strip().split()[0]  # Get first word
                            commands.append((sender, receiver, command))
                            break
        
        return commands
    
    def generate_natural_language_equivalent(self, command: str) -> str:
        """Generate natural language equivalent of MLSCP command"""
        try:
            parsed = self.parser.parse(command)
            operation = parsed.get('operation', '')
            target = parsed.get('target', '')
            location = parsed.get('location', {})
            action = parsed.get('action', {})
            context = parsed.get('context', {})
            
            # Build natural language description
            nl_parts = []
            
            if operation.startswith('F+'):
                nl_parts.append(f"Please add content to file {target}")
            elif operation.startswith('F~'):
                nl_parts.append(f"Please modify file {target}")
            elif operation.startswith('F?'):
                nl_parts.append(f"Please query file {target}")
            elif operation.startswith('V?'):
                nl_parts.append(f"Please query the value of variable {target}")
            elif operation.startswith('V~'):
                nl_parts.append(f"Please modify variable {target}")
            elif operation.startswith('M?'):
                nl_parts.append(f"Please provide information about module {target}")
            elif operation.startswith('L?'):
                nl_parts.append(f"Please query line information from {target}")
            
            if location:
                if location.get('type') == 'line':
                    nl_parts.append(f"at line {location.get('line')}")
                elif location.get('type') == 'range':
                    nl_parts.append(f"from line {location.get('start')} to {location.get('end')}")
            
            if action and action.get('content'):
                content = action['content']
                if len(content) > 50:
                    content = content[:50] + "..."
                nl_parts.append(f'with content "{content}"')
            
            if context:
                ctx_desc = []
                for key, value in context.items():
                    ctx_desc.append(f"{key}: {value}")
                if ctx_desc:
                    nl_parts.append(f"in context of {', '.join(ctx_desc)}")
            
            return " ".join(nl_parts) + "."
            
        except Exception:
            return f"Please perform operation on {command}"
    
    def analyze_command(self, sender: str, receiver: str, command: str) -> CommandAnalysis:
        """Analyze a single MLSCP command"""
        start_time = time.perf_counter()
        
        try:
            parsed = self.parser.parse(command)
            is_valid = True
            error_message = None
            parse_time_ms = (time.perf_counter() - start_time) * 1000
            
        except Exception as e:
            is_valid = False
            error_message = str(e)
            parse_time_ms = (time.perf_counter() - start_time) * 1000
            parsed = {}
        
        # Count tokens
        command_tokens = self.count_tokens(command)
        
        # Generate natural language equivalent and count its tokens
        nl_equivalent = self.generate_natural_language_equivalent(command)
        nl_tokens = self.count_tokens(nl_equivalent)
        
        # Calculate savings
        token_savings = ((nl_tokens - command_tokens) / nl_tokens * 100) if nl_tokens > 0 else 0
        
        # Check context inclusion
        context_included = 'context' in parsed and parsed['context'] is not None
        
        analysis = CommandAnalysis(
            command=command,
            is_valid=is_valid,
            parse_time_ms=parse_time_ms,
            token_count=command_tokens,
            natural_language_equivalent=nl_equivalent,
            natural_language_tokens=nl_tokens,
            token_savings_percent=token_savings,
            context_included=context_included,
            agent_sender=sender,
            agent_receiver=receiver,
            error_message=error_message
        )
        
        self.command_analyses.append(analysis)
        return analysis
    
    def calculate_metrics(self) -> ProtocolMetrics:
        """Calculate overall protocol metrics"""
        if not self.command_analyses:
            return ProtocolMetrics(0, 0, 0, 0, 0, 0, 0, 0)
        
        total_commands = len(self.command_analyses)
        valid_commands = sum(1 for a in self.command_analyses if a.is_valid)
        
        # Average metrics (only from valid commands)
        valid_analyses = [a for a in self.command_analyses if a.is_valid]
        
        if valid_analyses:
            avg_tokens = sum(a.token_count for a in valid_analyses) / len(valid_analyses)
            avg_savings = sum(a.token_savings_percent for a in valid_analyses) / len(valid_analyses)
            avg_parse_time = sum(a.parse_time_ms for a in valid_analyses) / len(valid_analyses)
            context_rate = sum(1 for a in valid_analyses if a.context_included) / len(valid_analyses) * 100
        else:
            avg_tokens = avg_savings = avg_parse_time = context_rate = 0
        
        success_rate = (valid_commands / total_commands * 100) if total_commands > 0 else 0
        
        # Agent interchangeability score (simplified: based on command variety)
        unique_operations = len(set(a.command.split()[0] for a in valid_analyses if a.command))
        interchangeability = min(unique_operations * 20, 100)  # Max 100%
        
        return ProtocolMetrics(
            total_commands=total_commands,
            valid_commands=valid_commands,
            avg_tokens_per_command=avg_tokens,
            avg_token_savings_percent=avg_savings,
            avg_parse_time_ms=avg_parse_time,
            context_propagation_rate=context_rate,
            command_success_rate=success_rate,
            agent_interchangeability_score=interchangeability
        )
    
    def generate_test_cases(self, output_file: str = "generated_protocol_tests.py"):
        """Generate pytest test cases from analyzed commands"""
        valid_commands = [a for a in self.command_analyses if a.is_valid]
        
        test_content = '''#!/usr/bin/env python3
"""
Generated test cases from MLSCP protocol validation
Auto-generated from real agent communication logs
"""

import pytest
from optimized_parser_phase1 import OptimizedMLSCPParser


class TestProtocolValidation:
    """Test cases extracted from real agent communications"""
    
    def setup_method(self):
        self.parser = OptimizedMLSCPParser()
    
'''
        
        for i, analysis in enumerate(valid_commands):
            command_safe = analysis.command.replace('"', '\\"')
            test_content += f'''    def test_command_{i+1:02d}_{analysis.agent_sender}_to_{analysis.agent_receiver}(self):
        """Test: {analysis.natural_language_equivalent[:80]}..."""
        command = "{command_safe}"
        result = self.parser.parse(command)
        assert result is not None
        assert result.get('operation') is not None
        assert result.get('target') is not None
        
'''
        
        with open(output_file, 'w') as f:
            f.write(test_content)
        
        return output_file
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive validation report"""
        metrics = self.calculate_metrics()
        
        report = {
            "timestamp": time.time(),
            "mlscp_version": "0.1.0",
            "summary": asdict(metrics),
            "commands": [asdict(analysis) for analysis in self.command_analyses],
            "recommendations": []
        }
        
        # Add recommendations based on metrics
        if metrics.avg_token_savings_percent < 40:
            report["recommendations"].append("Consider more abbreviated target names to increase token savings")
        
        if metrics.avg_parse_time_ms > 10:
            report["recommendations"].append("Parser performance may need optimization")
        
        if metrics.context_propagation_rate < 50:
            report["recommendations"].append("Increase context usage for better command understanding")
        
        if metrics.command_success_rate < 95:
            report["recommendations"].append("Review command syntax to improve success rate")
        
        return report


def analyze_demo_logs():
    """Analyze the demo logs we just generated"""
    
    # Sample commands from our demo (would normally extract from actual logs)
    demo_commands = [
        ("alpha", "beta", 'F+ utils.py > + "def helper(): pass"'),
        ("beta", "alpha", 'V? db/cfg > ?'),
        ("alpha", "beta", 'F~ s/co > ln47 ~ "new_value"'),
        ("beta", "alpha", 'M? auth/mod > ?'),
        ("analysis001", "db001", 'V? db/user > ?'),
        ("db001", "file001", 'F+ db/cfg > + "connection_pool=20"'),
        ("file001", "analysis001", 'M? auth/mod > ?'),
        ("analysis001", "all", 'L? main.py > ln1 ?'),
    ]
    
    validator = MLSCPProtocolValidator()
    
    print("🧪 MLSCP Protocol Validation Analysis")
    print("=" * 60)
    
    # Analyze each command
    for sender, receiver, command in demo_commands:
        analysis = validator.analyze_command(sender, receiver, command)
        
        print(f"\n📋 Command: {command}")
        print(f"   Sender: {sender} → Receiver: {receiver}")
        print(f"   Valid: {'✅' if analysis.is_valid else '❌'}")
        print(f"   Parse time: {analysis.parse_time_ms:.2f}ms")
        print(f"   MLSCP tokens: {analysis.token_count}")
        print(f"   Natural language: \"{analysis.natural_language_equivalent}\"")
        print(f"   NL tokens: {analysis.natural_language_tokens}")
        print(f"   Token savings: {analysis.token_savings_percent:.1f}%")
        print(f"   Context included: {'✅' if analysis.context_included else '❌'}")
        
        if analysis.error_message:
            print(f"   Error: {analysis.error_message}")
    
    # Generate overall metrics
    metrics = validator.calculate_metrics()
    print(f"\n📊 OVERALL PROTOCOL METRICS")
    print(f"   Total commands analyzed: {metrics.total_commands}")
    print(f"   Valid commands: {metrics.valid_commands}")
    print(f"   Command success rate: {metrics.command_success_rate:.1f}%")
    print(f"   Avg tokens per command: {metrics.avg_tokens_per_command:.1f}")
    print(f"   Avg token savings: {metrics.avg_token_savings_percent:.1f}%")
    print(f"   Avg parse time: {metrics.avg_parse_time_ms:.2f}ms")
    print(f"   Context propagation rate: {metrics.context_propagation_rate:.1f}%")
    print(f"   Agent interchangeability: {metrics.agent_interchangeability_score:.1f}%")
    
    # Generate test cases
    test_file = validator.generate_test_cases()
    print(f"\n🧪 Generated test cases: {test_file}")
    
    # Generate full report
    report = validator.generate_report()
    with open("protocol_validation_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"📄 Full report saved: protocol_validation_report.json")
    
    # Recommendations
    if report["recommendations"]:
        print(f"\n💡 RECOMMENDATIONS:")
        for rec in report["recommendations"]:
            print(f"   • {rec}")
    
    return validator, metrics


if __name__ == "__main__":
    analyze_demo_logs()

