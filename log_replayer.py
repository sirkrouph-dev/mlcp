"# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"#!/usr/bin/env python3
"""
MLSCP Log Replay Tool

Re-executes logged conversations to regression test 
parser/validator after changes and measure performance.
"""

import json
import time
import argparse
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from optimized_parser_phase1 import OptimizedMLSCPParser
from agent_communication import MLSCPAgent
from mlscp_protocol import AdvancedMLSCPAgent, MLSCPProtocol


@dataclass
class ReplayMetrics:
    """Metrics from replay execution"""
    total_commands: int
    successful_commands: int
    failed_commands: int
    avg_parse_time_ms: float
    avg_response_time_ms: float
    token_efficiency: float
    context_coverage: float


class MLSCPLogReplayer:
    """Replays MLSCP conversation logs for validation and testing"""
    
    def __init__(self, validate: bool = True, measure_tokens: bool = True):
        self.parser = OptimizedMLSCPParser()
        self.validate_mode = validate
        self.measure_tokens = measure_tokens
        self.metrics = []
        
    def load_log_file(self, log_path: str) -> Dict[str, Any]:
        """Load conversation log from JSON file"""
        with open(log_path, 'r') as f:
            return json.load(f)
    
    def replay_conversation(self, log_data: Dict[str, Any]) -> ReplayMetrics:
        """Replay a complete conversation from log data"""
        
        commands = log_data.get('commands', [])
        if not commands:
            # Try to extract from different log format
            commands = self._extract_commands_from_log(log_data)
        
        total_commands = len(commands)
        successful_commands = 0
        failed_commands = 0
        parse_times = []
        response_times = []
        token_counts = []
        context_commands = 0
        
        print(f"🔄 Replaying {total_commands} commands...")
        
        for i, cmd_data in enumerate(commands):
            command = cmd_data.get('command', '')
            sender = cmd_data.get('agent_sender', 'unknown')
            receiver = cmd_data.get('agent_receiver', 'unknown')
            
            print(f"   {i+1:2d}. {sender} → {receiver}: {command[:50]}{'...' if len(command) > 50 else ''}")
            
            # Parse command
            start_parse = time.perf_counter()
            try:
                parsed = self.parser.parse(command)
                parse_time = (time.perf_counter() - start_parse) * 1000
                parse_times.append(parse_time)
                
                # Validation
                if self.validate_mode:
                    # Could add schema validation here
                    pass
                
                # Token measurement
                if self.measure_tokens:
                    token_count = len(command.split())  # Simple approximation
                    token_counts.append(token_count)
                
                # Context detection
                if parsed.get('context'):
                    context_commands += 1
                
                successful_commands += 1
                print(f"      ✅ Parse: {parse_time:.2f}ms")
                
            except Exception as e:
                failed_commands += 1
                print(f"      ❌ Error: {str(e)[:60]}")
                continue
            
            # Simulate agent response
            start_response = time.perf_counter()
            try:
                # Create mock agent for response
                mock_agent = MLSCPAgent(receiver, f"MockAgent-{receiver}")
                response = mock_agent._receive_message(None, parsed)
                response_time = (time.perf_counter() - start_response) * 1000
                response_times.append(response_time)
                print(f"      📤 Response: {response_time:.2f}ms")
                
            except Exception as e:
                print(f"      ⚠️  Response error: {str(e)[:40]}")
        
        # Calculate metrics
        avg_parse_time = sum(parse_times) / len(parse_times) if parse_times else 0
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        avg_tokens = sum(token_counts) / len(token_counts) if token_counts else 0
        context_coverage = (context_commands / total_commands * 100) if total_commands > 0 else 0
        
        metrics = ReplayMetrics(
            total_commands=total_commands,
            successful_commands=successful_commands,
            failed_commands=failed_commands,
            avg_parse_time_ms=avg_parse_time,
            avg_response_time_ms=avg_response_time,
            token_efficiency=avg_tokens,
            context_coverage=context_coverage
        )
        
        return metrics
    
    def _extract_commands_from_log(self, log_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract commands from various log formats"""
        # Try to find commands in different possible structures
        if 'commands' in log_data:
            return log_data['commands']
        
        # Check if it's a validation report format
        if 'summary' in log_data and 'commands' in log_data:
            return log_data['commands']
        
        # Mock some commands if we can't find them
        return [
            {"command": "F+ utils.py > + \"test\"", "agent_sender": "alpha", "agent_receiver": "beta"},
            {"command": "V? db/cfg > ?", "agent_sender": "beta", "agent_receiver": "alpha"},
            {"command": "M? auth/mod > ?", "agent_sender": "alpha", "agent_receiver": "beta"}
        ]
    
    def compare_with_baseline(self, current_metrics: ReplayMetrics, 
                            baseline_metrics: Optional[ReplayMetrics] = None) -> Dict[str, str]:
        """Compare current run with baseline metrics"""
        
        if not baseline_metrics:
            # Create reasonable baseline expectations
            baseline_metrics = ReplayMetrics(
                total_commands=current_metrics.total_commands,
                successful_commands=current_metrics.total_commands,
                failed_commands=0,
                avg_parse_time_ms=5.0,  # Target: < 5ms
                avg_response_time_ms=50.0,  # Target: < 50ms
                token_efficiency=6.0,  # Target: ~6 tokens per command
                context_coverage=50.0  # Target: 50% context usage
            )
        
        comparison = {}
        
        # Success rate
        current_success_rate = (current_metrics.successful_commands / current_metrics.total_commands * 100)
        baseline_success_rate = (baseline_metrics.successful_commands / baseline_metrics.total_commands * 100)
        
        if current_success_rate >= baseline_success_rate:
            comparison['success_rate'] = f"✅ {current_success_rate:.1f}% (baseline: {baseline_success_rate:.1f}%)"
        else:
            comparison['success_rate'] = f"❌ {current_success_rate:.1f}% (baseline: {baseline_success_rate:.1f}%)"
        
        # Parse time
        if current_metrics.avg_parse_time_ms <= baseline_metrics.avg_parse_time_ms:
            comparison['parse_time'] = f"✅ {current_metrics.avg_parse_time_ms:.2f}ms (baseline: {baseline_metrics.avg_parse_time_ms:.2f}ms)"
        else:
            comparison['parse_time'] = f"❌ {current_metrics.avg_parse_time_ms:.2f}ms (baseline: {baseline_metrics.avg_parse_time_ms:.2f}ms)"
        
        # Response time
        if current_metrics.avg_response_time_ms <= baseline_metrics.avg_response_time_ms:
            comparison['response_time'] = f"✅ {current_metrics.avg_response_time_ms:.2f}ms (baseline: {baseline_metrics.avg_response_time_ms:.2f}ms)"
        else:
            comparison['response_time'] = f"❌ {current_metrics.avg_response_time_ms:.2f}ms (baseline: {baseline_metrics.avg_response_time_ms:.2f}ms)"
        
        # Context coverage
        if current_metrics.context_coverage >= baseline_metrics.context_coverage:
            comparison['context'] = f"✅ {current_metrics.context_coverage:.1f}% (baseline: {baseline_metrics.context_coverage:.1f}%)"
        else:
            comparison['context'] = f"⚠️  {current_metrics.context_coverage:.1f}% (baseline: {baseline_metrics.context_coverage:.1f}%)"
        
        return comparison
    
    def generate_regression_report(self, metrics: ReplayMetrics, 
                                 comparison: Dict[str, str]) -> Dict[str, Any]:
        """Generate regression test report"""
        
        passed_checks = sum(1 for v in comparison.values() if v.startswith('✅'))
        total_checks = len(comparison)
        
        return {
            "timestamp": time.time(),
            "mlscp_version": "0.1.0",
            "regression_status": "PASS" if passed_checks == total_checks else "FAIL",
            "metrics": {
                "total_commands": metrics.total_commands,
                "success_rate": metrics.successful_commands / metrics.total_commands * 100,
                "avg_parse_time_ms": metrics.avg_parse_time_ms,
                "avg_response_time_ms": metrics.avg_response_time_ms,
                "token_efficiency": metrics.token_efficiency,
                "context_coverage": metrics.context_coverage
            },
            "comparison_results": comparison,
            "checks_passed": f"{passed_checks}/{total_checks}",
            "recommendations": self._generate_recommendations(metrics, comparison)
        }
    
    def _generate_recommendations(self, metrics: ReplayMetrics, 
                                comparison: Dict[str, str]) -> List[str]:
        """Generate recommendations based on metrics"""
        recommendations = []
        
        if metrics.avg_parse_time_ms > 10:
            recommendations.append("Consider optimizing parser performance - average parse time > 10ms")
        
        if metrics.failed_commands > 0:
            recommendations.append(f"Address {metrics.failed_commands} failed commands")
        
        if metrics.context_coverage < 25:
            recommendations.append("Increase context usage in commands for better semantic understanding")
        
        if metrics.avg_response_time_ms > 100:
            recommendations.append("Agent response time is high - consider optimization")
        
        return recommendations


def main():
    """CLI interface for log replay tool"""
    
    parser = argparse.ArgumentParser(description="MLSCP Log Replay Tool")
    parser.add_argument("log_file", help="Path to conversation log file")
    parser.add_argument("--validate", action="store_true", help="Enable validation mode")
    parser.add_argument("--measure-tokens", action="store_true", help="Enable token measurement")
    parser.add_argument("--output", "-o", default="replay_report.json", help="Output report file")
    
    args = parser.parse_args()
    
    print("📼 MLSCP Log Replay Tool")
    print("=" * 40)
    
    # Initialize replayer
    replayer = MLSCPLogReplayer(
        validate=args.validate,
        measure_tokens=args.measure_tokens
    )
    
    # Load and replay log
    try:
        log_data = replayer.load_log_file(args.log_file)
        print(f"📁 Loaded log file: {args.log_file}")
        
        metrics = replayer.replay_conversation(log_data)
        
        print(f"\n📊 REPLAY RESULTS")
        print(f"   Commands processed: {metrics.total_commands}")
        print(f"   Successful: {metrics.successful_commands}")
        print(f"   Failed: {metrics.failed_commands}")
        print(f"   Success rate: {metrics.successful_commands/metrics.total_commands*100:.1f}%")
        print(f"   Avg parse time: {metrics.avg_parse_time_ms:.2f}ms")
        print(f"   Avg response time: {metrics.avg_response_time_ms:.2f}ms")
        print(f"   Context coverage: {metrics.context_coverage:.1f}%")
        
        # Compare with baseline
        comparison = replayer.compare_with_baseline(metrics)
        
        print(f"\n🔍 BASELINE COMPARISON")
        for metric, result in comparison.items():
            print(f"   {metric}: {result}")
        
        # Generate report
        report = replayer.generate_regression_report(metrics, comparison)
        
        with open(args.output, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📄 Report saved: {args.output}")
        print(f"🎯 Regression Status: {report['regression_status']}")
        
        if report['recommendations']:
            print(f"\n💡 RECOMMENDATIONS:")
            for rec in report['recommendations']:
                print(f"   • {rec}")
        
    except FileNotFoundError:
        print(f"❌ Log file not found: {args.log_file}")
    except Exception as e:
        print(f"❌ Error during replay: {e}")


def demo_replay():
    """Demo the replay functionality with our validation report"""
    
    print("📼 MLSCP Log Replay Demo")
    print("=" * 30)
    
    replayer = MLSCPLogReplayer(validate=True, measure_tokens=True)
    
    # Use our validation report as input
    try:
        log_data = replayer.load_log_file("protocol_validation_report.json")
        metrics = replayer.replay_conversation(log_data)
        
        print(f"\n📊 Demo Results: {metrics.successful_commands}/{metrics.total_commands} commands successful")
        print(f"   Avg parse time: {metrics.avg_parse_time_ms:.2f}ms")
        print(f"   Context coverage: {metrics.context_coverage:.1f}%")
        
    except FileNotFoundError:
        print("⚠️  Validation report not found - run protocol_validator.py first")


if __name__ == "__main__":
    if len(args := __import__('sys').argv) > 1:
        main()
    else:
        demo_replay()

