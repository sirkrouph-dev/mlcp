"# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"#!/usr/bin/env python3
"""
MLSCP Protocol Stress Testing Tool

Tests error handling, malformed commands, edge cases,
and agent interchangeability scenarios.
"""

import json
import time
import random
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from optimized_parser_phase1 import OptimizedMLSCPParser
from mlscp_grammar_parser import InvalidSyntaxError, ValidationError
from agent_communication import MLSCPAgent
from mlscp_protocol import AdvancedMLSCPAgent, MLSCPProtocol


@dataclass
class StressTestResult:
    """Result of a stress test scenario"""
    test_name: str
    command: str
    expected_outcome: str
    actual_outcome: str
    success: bool
    error_message: str = ""
    response_time_ms: float = 0.0


class MLSCPStressTester:
    """Comprehensive stress testing for MLSCP protocol"""
    
    def __init__(self):
        self.parser = OptimizedMLSCPParser()
        self.results: List[StressTestResult] = []
        
    def test_malformed_commands(self) -> List[StressTestResult]:
        """Test various malformed command scenarios"""
        
        malformed_tests = [
            # Missing components
            ("F+", "InvalidSyntaxError", "Missing target"),
            ("F+ target", "InvalidSyntaxError", "Missing action separator"),
            ("F+ target >", "InvalidSyntaxError", "Missing action"),
            
            # Invalid operations
            ("X+ target > + 'content'", "InvalidSyntaxError", "Invalid operation type"),
            ("F% target > + 'content'", "InvalidSyntaxError", "Invalid operation modifier"),
            ("FF+ target > + 'content'", "InvalidSyntaxError", "Double operation"),
            
            # Invalid targets
            ("F+ > + 'content'", "InvalidSyntaxError", "Empty target"),
            ("F+ target@invalid > + 'content'", "InvalidSyntaxError", "Invalid target characters"),
            ("F+ very_very_very_very_very_very_very_very_long_target_name_over_50_chars > + 'content'", "ValidationError", "Target too long"),
            
            # Invalid locations
            ("F+ target > ln0 + 'content'", "InvalidSyntaxError", "Line number 0"),
            ("F+ target > ln999999999 + 'content'", "InvalidSyntaxError", "Line number too large"),
            ("F+ target > ln-5 + 'content'", "InvalidSyntaxError", "Negative line number"),
            ("F+ target > ln1- + 'content'", "InvalidSyntaxError", "Invalid range format"),
            
            # Invalid actions
            ("F+ target > % 'content'", "InvalidSyntaxError", "Invalid action operator"),
            ("F+ target > + ", "InvalidSyntaxError", "Missing content"),
            ("F+ target > + 'unclosed quote", "InvalidSyntaxError", "Unclosed quote"),
            
            # Invalid context
            ("F+ target > + 'content' CTX", "InvalidSyntaxError", "Missing context object"),
            ("F+ target > + 'content' CTX{invalid}", "InvalidSyntaxError", "Invalid JSON context"),
            ("F+ target > + 'content' CTX{\"key\":}", "InvalidSyntaxError", "Incomplete JSON"),
        ]
        
        results = []
        
        for command, expected_error, description in malformed_tests:
            start_time = time.perf_counter()
            
            try:
                result = self.parser.parse(command)
                # Should not succeed
                actual_outcome = "SUCCESS"
                success = False
                error_msg = f"Command unexpectedly parsed: {result}"
                
            except Exception as e:
                actual_outcome = type(e).__name__
                error_msg = str(e)
                success = (actual_outcome == expected_error)
            
            response_time = (time.perf_counter() - start_time) * 1000
            
            test_result = StressTestResult(
                test_name=f"Malformed: {description}",
                command=command,
                expected_outcome=expected_error,
                actual_outcome=actual_outcome,
                success=success,
                error_message=error_msg,
                response_time_ms=response_time
            )
            
            results.append(test_result)
            self.results.append(test_result)
        
        return results
    
    def test_agent_interchangeability(self) -> List[StressTestResult]:
        """Test that different agents handle same commands consistently"""
        
        # Create multiple agents with same specialization
        db_agent1 = AdvancedMLSCPAgent("db001", "DatabaseBot1", "database")
        db_agent2 = AdvancedMLSCPAgent("db002", "DatabaseBot2", "database")
        
        file_agent1 = AdvancedMLSCPAgent("file001", "FileBot1", "fileops")
        file_agent2 = AdvancedMLSCPAgent("file002", "FileBot2", "fileops")
        
        test_commands = [
            'V? db/cfg > ?',
            'V~ db/user > ~ "new_value"',
            'F+ utils.py > + "def helper(): pass"',
            'F~ config.py > ln47 ~ "updated_line"',
        ]
        
        results = []
        
        for command in test_commands:
            # Test database agents
            if command.startswith('V'):
                response1 = db_agent1._receive_message(None, self.parser.parse(command))
                response2 = db_agent2._receive_message(None, self.parser.parse(command))
                
                # Check if responses are consistent
                success = (response1.get('status') == response2.get('status'))
                
                test_result = StressTestResult(
                    test_name="Agent Interchangeability: Database agents",
                    command=command,
                    expected_outcome="Consistent responses",
                    actual_outcome=f"Agent1: {response1.get('status')}, Agent2: {response2.get('status')}",
                    success=success
                )
                
            # Test file agents
            elif command.startswith('F'):
                response1 = file_agent1._receive_message(None, self.parser.parse(command))
                response2 = file_agent2._receive_message(None, self.parser.parse(command))
                
                success = (response1.get('status') == response2.get('status'))
                
                test_result = StressTestResult(
                    test_name="Agent Interchangeability: File agents",
                    command=command,
                    expected_outcome="Consistent responses",
                    actual_outcome=f"Agent1: {response1.get('status')}, Agent2: {response2.get('status')}",
                    success=success
                )
            
            results.append(test_result)
            self.results.append(test_result)
        
        return results
    
    def test_context_propagation(self) -> List[StressTestResult]:
        """Test context handling and propagation"""
        
        context_tests = [
            # Valid contexts
            ('F+ target > + "content" CTX{"intent":"test"}', "SUCCESS", "Simple context"),
            ('F+ target > + "content" CTX{"intent":"test","priority":"high"}', "SUCCESS", "Multi-property context"),
            ('F+ target > + "content" CTX{"intent":"test","confidence":0.95}', "SUCCESS", "Numeric context value"),
            
            # Edge case contexts  
            ('F+ target > + "content" CTX{}', "SUCCESS", "Empty context"),
            ('F+ target > + "content" CTX{"":"value"}', "SUCCESS", "Empty key"),
            ('F+ target > + "content" CTX{"key":""}', "SUCCESS", "Empty value"),
        ]
        
        results = []
        
        for command, expected, description in context_tests:
            start_time = time.perf_counter()
            
            try:
                result = self.parser.parse(command)
                actual_outcome = "SUCCESS"
                success = (actual_outcome == expected)
                error_msg = ""
                
                # Check context extraction
                if result.get('context'):
                    error_msg = f"Context: {result['context']}"
                    
            except Exception as e:
                actual_outcome = type(e).__name__
                error_msg = str(e)
                success = (actual_outcome == expected)
            
            response_time = (time.perf_counter() - start_time) * 1000
            
            test_result = StressTestResult(
                test_name=f"Context: {description}",
                command=command,
                expected_outcome=expected,
                actual_outcome=actual_outcome,
                success=success,
                error_message=error_msg,
                response_time_ms=response_time
            )
            
            results.append(test_result)
            self.results.append(test_result)
        
        return results
    
    def test_performance_under_load(self, num_commands: int = 100) -> List[StressTestResult]:
        """Test parser performance under load"""
        
        # Generate random valid commands
        operations = ['F+', 'F~', 'F?', 'V+', 'V~', 'V?', 'L?', 'M?']
        targets = ['src/main', 'db/cfg', 'utils/helper', 'config.py', 'app/model']
        locations = ['', ' ln47', ' ln1-10', ' pt"pattern"']
        contents = ['"simple"', '"complex content here"', 'base64:dGVzdA==']
        
        commands = []
        for _ in range(num_commands):
            op = random.choice(operations)
            target = random.choice(targets)
            loc = random.choice(locations)
            content = random.choice(contents)
            
            if op.endswith('?'):
                cmd = f'{op} {target}{loc} > ?'
            else:
                action_op = '+' if op.endswith('+') else '~'
                cmd = f'{op} {target}{loc} > {action_op} {content}'
            
            commands.append(cmd)
        
        # Test bulk parsing
        start_time = time.perf_counter()
        successful_parses = 0
        
        for command in commands:
            try:
                self.parser.parse(command)
                successful_parses += 1
            except:
                pass
        
        total_time = (time.perf_counter() - start_time) * 1000
        avg_time_per_command = total_time / num_commands
        
        # Performance test result
        success = avg_time_per_command < 10.0  # Should be < 10ms per command
        
        test_result = StressTestResult(
            test_name=f"Performance: {num_commands} commands",
            command=f"{num_commands} random commands",
            expected_outcome="< 10ms avg per command",
            actual_outcome=f"{avg_time_per_command:.2f}ms avg per command",
            success=success,
            error_message=f"Success rate: {successful_parses}/{num_commands} ({successful_parses/num_commands*100:.1f}%)",
            response_time_ms=total_time
        )
        
        self.results.append(test_result)
        return [test_result]
    
    def generate_stress_report(self) -> Dict[str, Any]:
        """Generate comprehensive stress test report"""
        
        total_tests = len(self.results)
        successful_tests = sum(1 for r in self.results if r.success)
        
        report = {
            "timestamp": time.time(),
            "summary": {
                "total_tests": total_tests,
                "successful_tests": successful_tests,
                "success_rate": (successful_tests / total_tests * 100) if total_tests > 0 else 0,
                "avg_response_time_ms": sum(r.response_time_ms for r in self.results) / total_tests if total_tests > 0 else 0
            },
            "test_categories": {
                "malformed_commands": len([r for r in self.results if "Malformed" in r.test_name]),
                "agent_interchangeability": len([r for r in self.results if "Interchangeability" in r.test_name]),
                "context_propagation": len([r for r in self.results if "Context" in r.test_name]),
                "performance": len([r for r in self.results if "Performance" in r.test_name])
            },
            "failed_tests": [
                {
                    "test_name": r.test_name,
                    "command": r.command,
                    "expected": r.expected_outcome,
                    "actual": r.actual_outcome,
                    "error": r.error_message
                }
                for r in self.results if not r.success
            ],
            "performance_metrics": {
                "fastest_test_ms": min(r.response_time_ms for r in self.results) if self.results else 0,
                "slowest_test_ms": max(r.response_time_ms for r in self.results) if self.results else 0,
                "avg_malformed_detection_time": sum(r.response_time_ms for r in self.results if "Malformed" in r.test_name) / max(1, len([r for r in self.results if "Malformed" in r.test_name]))
            }
        }
        
        return report


def run_comprehensive_stress_tests():
    """Run all stress tests and generate report"""
    
    print("🔥 MLSCP Protocol Stress Testing")
    print("=" * 50)
    
    tester = MLSCPStressTester()
    
    # Run all test categories
    print("\n1️⃣  Testing malformed commands...")
    malformed_results = tester.test_malformed_commands()
    print(f"   Completed {len(malformed_results)} malformed command tests")
    
    print("\n2️⃣  Testing agent interchangeability...")
    interop_results = tester.test_agent_interchangeability()
    print(f"   Completed {len(interop_results)} interchangeability tests")
    
    print("\n3️⃣  Testing context propagation...")
    context_results = tester.test_context_propagation()
    print(f"   Completed {len(context_results)} context tests")
    
    print("\n4️⃣  Testing performance under load...")
    perf_results = tester.test_performance_under_load(200)
    print(f"   Completed {len(perf_results)} performance tests")
    
    # Generate report
    report = tester.generate_stress_report()
    
    print(f"\n📊 STRESS TEST RESULTS")
    print(f"   Total tests: {report['summary']['total_tests']}")
    print(f"   Success rate: {report['summary']['success_rate']:.1f}%")
    print(f"   Avg response time: {report['summary']['avg_response_time_ms']:.2f}ms")
    
    print(f"\n⚡ PERFORMANCE METRICS")
    perf = report['performance_metrics']
    print(f"   Fastest test: {perf['fastest_test_ms']:.2f}ms")
    print(f"   Slowest test: {perf['slowest_test_ms']:.2f}ms")
    print(f"   Error detection avg: {perf['avg_malformed_detection_time']:.2f}ms")
    
    # Show failed tests
    if report['failed_tests']:
        print(f"\n❌ FAILED TESTS ({len(report['failed_tests'])}):")
        for failed in report['failed_tests'][:5]:  # Show first 5
            print(f"   • {failed['test_name']}")
            print(f"     Command: {failed['command']}")
            print(f"     Expected: {failed['expected']}, Got: {failed['actual']}")
    else:
        print(f"\n✅ ALL TESTS PASSED!")
    
    # Save report
    with open("stress_test_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Full report saved: stress_test_report.json")
    
    return tester, report


if __name__ == "__main__":
    run_comprehensive_stress_tests()

