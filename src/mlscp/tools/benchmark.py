#!/usr/bin/env python3
# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"""
MLSCP Protocol Benchmarking System

Compares MLSCP vs natural language communication in terms of:
- Token efficiency
- Response time
- Processing speed
- Communication overhead

Requires: ollama (pip install ollama)
"""

import asyncio
import json
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Tuple

# Lazy import for ollama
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
                "MLSCPBenchmark requires 'ollama' package. "
                "Install it with: pip install ollama\n"
                "Also ensure Ollama is running: https://ollama.ai"
            )
    return _ollama

# Import Qwen2MicroAgent lazily when needed
def _get_qwen_agent():
    from ..agents.qwen_micro import Qwen2MicroAgent
    return Qwen2MicroAgent


@dataclass
class BenchmarkResult:
    """Results from a single benchmark test"""
    scenario: str
    mlscp_tokens: int
    natural_tokens: int
    mlscp_time_ms: float
    natural_time_ms: float
    token_savings_percent: float
    time_difference_ms: float
    success_rate: float


class MLSCPBenchmark:
    """Comprehensive benchmarking system for MLSCP protocol"""
    
    def __init__(self):
        self.test_scenarios = self._create_benchmark_scenarios()
        
    def _create_benchmark_scenarios(self) -> List[Dict[str, Any]]:
        """Create realistic scenarios for benchmarking"""
        return [
            {
                "name": "File Creation",
                "task": "Create a configuration file with debug settings",
                "mlscp_command": 'F+ config.json > + "{\\"debug\\": true, \\"level\\": \\"info\\"}"',
                "natural_language": "Please create a new configuration file named config.json and set the debug flag to true and the logging level to info for development purposes"
            },
            {
                "name": "Data Query", 
                "task": "Check the current user count in the system",
                "mlscp_command": "V? user_count > ?",
                "natural_language": "Can you please check and retrieve the current number of users that are registered in our system database?"
            },
            {
                "name": "Module Loading",
                "task": "Load authentication module with security configuration",
                "mlscp_command": "M+ auth_module > @ security=high encryption=aes256",
                "natural_language": "I need you to load the authentication module and configure it with high security settings and AES-256 encryption for enhanced protection"
            },
            {
                "name": "File Processing",
                "task": "Process log file and extract error lines",
                "mlscp_command": "F~ application.log > @ filter=ERROR lines=100-200",
                "natural_language": "Please process the application log file and extract only the error messages from lines 100 to 200 for debugging analysis"
            },
            {
                "name": "Variable Update",
                "task": "Update system status to maintenance mode",
                "mlscp_command": 'V~ system_status > ~ "maintenance"',
                "natural_language": "Please update the system status variable to indicate that we are currently in maintenance mode for scheduled updates"
            },
            {
                "name": "Complex Configuration",
                "task": "Set up monitoring with multiple parameters",
                "mlscp_command": "M+ monitor > @ interval=30s threshold=80 alerts=true dashboard=enabled",
                "natural_language": "Please set up the monitoring module with a 30-second check interval, alert threshold at 80 percent, enable alert notifications, and activate the monitoring dashboard"
            }
        ]
    
    def count_tokens(self, text: str) -> int:
        """Estimate token count (approximation using word count and character analysis)"""
        # Simple approximation: words + special characters/4
        words = len(text.split())
        special_chars = sum(1 for c in text if not c.isalnum() and not c.isspace())
        return words + (special_chars // 4)
    
    async def benchmark_mlscp_processing(self, command: str) -> Tuple[float, bool]:
        """Benchmark MLSCP command processing time"""
        start_time = time.perf_counter()
        
        try:
            # Create test agent for processing (lazy-loaded)
            Qwen2MicroAgent = _get_qwen_agent()
            agent = Qwen2MicroAgent("test", "BenchmarkBot", "file_manager")
            
            # Parse and validate command
            parsed = agent.parser.parse(command)
            
            # Simulate processing
            if parsed['operation'].startswith('F'):
                result = agent._handle_file_operation(parsed)
            elif parsed['operation'].startswith('V'):
                result = agent._handle_variable_operation(parsed)
            elif parsed['operation'].startswith('M'):
                result = agent._handle_module_operation(parsed)
            else:
                result = agent._handle_generic_operation(parsed)
            
            processing_time = (time.perf_counter() - start_time) * 1000
            success = result.get('status') in ['success', 'partial']
            
            return processing_time, success
            
        except Exception:
            processing_time = (time.perf_counter() - start_time) * 1000
            return processing_time, False
    
    async def benchmark_natural_language_processing(self, text: str) -> Tuple[float, bool]:
        """Benchmark natural language processing time"""
        start_time = time.perf_counter()
        
        try:
            # Simulate natural language processing with Qwen2 (lazy-loaded)
            response = _get_ollama().chat(
                model='qwen2.5:0.5b-instruct',
                messages=[
                    {
                        'role': 'system', 
                        'content': 'You are a helpful assistant. Process the user request and provide a brief response.'
                    },
                    {'role': 'user', 'content': text}
                ],
                options={
                    'temperature': 0.3,
                    'num_predict': 50
                }
            )
            
            processing_time = (time.perf_counter() - start_time) * 1000
            success = len(response['message']['content']) > 0
            
            return processing_time, success
            
        except Exception:
            processing_time = (time.perf_counter() - start_time) * 1000
            return processing_time, False
    
    async def run_comprehensive_benchmark(self) -> List[BenchmarkResult]:
        """Run comprehensive benchmark across all scenarios"""
        print("🚀 Starting MLSCP Protocol Benchmark")
        print("=" * 50)
        
        results = []
        
        for i, scenario in enumerate(self.test_scenarios, 1):
            print(f"\n📊 Benchmarking: {scenario['name']} ({i}/{len(self.test_scenarios)})")
            
            # Count tokens
            mlscp_tokens = self.count_tokens(scenario['mlscp_command'])
            natural_tokens = self.count_tokens(scenario['natural_language'])
            
            # Benchmark processing times (run multiple times for accuracy)
            mlscp_times = []
            natural_times = []
            mlscp_successes = []
            natural_successes = []
            
            for _ in range(3):  # Run 3 times and average
                mlscp_time, mlscp_success = await self.benchmark_mlscp_processing(scenario['mlscp_command'])
                natural_time, natural_success = await self.benchmark_natural_language_processing(scenario['natural_language'])
                
                mlscp_times.append(mlscp_time)
                natural_times.append(natural_time)
                mlscp_successes.append(mlscp_success)
                natural_successes.append(natural_success)
            
            # Calculate averages
            avg_mlscp_time = sum(mlscp_times) / len(mlscp_times)
            avg_natural_time = sum(natural_times) / len(natural_times)
            
            # Calculate metrics
            token_savings = ((natural_tokens - mlscp_tokens) / natural_tokens) * 100
            time_difference = avg_natural_time - avg_mlscp_time
            success_rate = (sum(mlscp_successes) / len(mlscp_successes)) * 100
            
            result = BenchmarkResult(
                scenario=scenario['name'],
                mlscp_tokens=mlscp_tokens,
                natural_tokens=natural_tokens,
                mlscp_time_ms=avg_mlscp_time,
                natural_time_ms=avg_natural_time,
                token_savings_percent=token_savings,
                time_difference_ms=time_difference,
                success_rate=success_rate
            )
            
            results.append(result)
            
            # Print individual result
            print(f"  MLSCP: {mlscp_tokens} tokens, {avg_mlscp_time:.2f}ms")
            print(f"  Natural: {natural_tokens} tokens, {avg_natural_time:.2f}ms")
            print(f"  Savings: {token_savings:.1f}% tokens, {time_difference:.2f}ms faster")
        
        return results
    
    def generate_benchmark_report(self, results: List[BenchmarkResult]) -> Dict[str, Any]:
        """Generate comprehensive benchmark report"""
        
        # Calculate overall statistics
        total_mlscp_tokens = sum(r.mlscp_tokens for r in results)
        total_natural_tokens = sum(r.natural_tokens for r in results)
        avg_token_savings = sum(r.token_savings_percent for r in results) / len(results)
        avg_time_savings = sum(r.time_difference_ms for r in results) / len(results)
        avg_success_rate = sum(r.success_rate for r in results) / len(results)
        
        # Performance calculations
        total_time_mlscp = sum(r.mlscp_time_ms for r in results)
        total_time_natural = sum(r.natural_time_ms for r in results)
        
        report = {
            "benchmark_metadata": {
                "timestamp": datetime.now().isoformat(),
                "total_scenarios": len(results),
                "model_used": "qwen2.5:0.5b-instruct"
            },
            "overall_metrics": {
                "token_efficiency": {
                    "mlscp_total_tokens": total_mlscp_tokens,
                    "natural_total_tokens": total_natural_tokens,
                    "average_token_savings_percent": avg_token_savings,
                    "compression_ratio": total_natural_tokens / total_mlscp_tokens if total_mlscp_tokens > 0 else 0
                },
                "time_performance": {
                    "mlscp_total_time_ms": total_time_mlscp,
                    "natural_total_time_ms": total_time_natural,
                    "average_time_savings_ms": avg_time_savings,
                    "speedup_factor": total_time_natural / total_time_mlscp if total_time_mlscp > 0 else 0
                },
                "reliability": {
                    "average_success_rate_percent": avg_success_rate
                }
            },
            "detailed_results": [
                {
                    "scenario": r.scenario,
                    "tokens": {
                        "mlscp": r.mlscp_tokens,
                        "natural": r.natural_tokens,
                        "savings_percent": r.token_savings_percent
                    },
                    "performance": {
                        "mlscp_time_ms": r.mlscp_time_ms,
                        "natural_time_ms": r.natural_time_ms,
                        "time_savings_ms": r.time_difference_ms
                    },
                    "success_rate_percent": r.success_rate
                }
                for r in results
            ]
        }
        
        return report
    
    def print_benchmark_summary(self, report: Dict[str, Any]):
        """Print formatted benchmark summary"""
        print("\n" + "="*60)
        print("📊 MLSCP PROTOCOL BENCHMARK SUMMARY")
        print("="*60)
        
        overall = report["overall_metrics"]
        
        print(f"\n🎯 TOKEN EFFICIENCY:")
        print(f"   MLSCP Total Tokens: {overall['token_efficiency']['mlscp_total_tokens']}")
        print(f"   Natural Total Tokens: {overall['token_efficiency']['natural_total_tokens']}")
        print(f"   Average Token Savings: {overall['token_efficiency']['average_token_savings_percent']:.1f}%")
        print(f"   Compression Ratio: {overall['token_efficiency']['compression_ratio']:.2f}x")
        
        print(f"\n⚡ TIME PERFORMANCE:")
        print(f"   MLSCP Total Time: {overall['time_performance']['mlscp_total_time_ms']:.2f}ms")
        print(f"   Natural Total Time: {overall['time_performance']['natural_total_time_ms']:.2f}ms")
        print(f"   Average Time Savings: {overall['time_performance']['average_time_savings_ms']:.2f}ms")
        print(f"   Speedup Factor: {overall['time_performance']['speedup_factor']:.2f}x")
        
        print(f"\n✅ RELIABILITY:")
        print(f"   Success Rate: {overall['reliability']['average_success_rate_percent']:.1f}%")
        
        print(f"\n📋 DETAILED BREAKDOWN:")
        for result in report["detailed_results"]:
            tokens = result["tokens"]
            perf = result["performance"]
            print(f"   {result['scenario']}:")
            print(f"     Tokens: {tokens['mlscp']} vs {tokens['natural']} ({tokens['savings_percent']:.1f}% saved)")
            print(f"     Time: {perf['mlscp_time_ms']:.2f}ms vs {perf['natural_time_ms']:.2f}ms ({perf['time_savings_ms']:.2f}ms saved)")


async def main():
    """Run the complete benchmark suite"""
    benchmark = MLSCPBenchmark()
    
    # Run benchmarks
    results = await benchmark.run_comprehensive_benchmark()
    
    # Generate report
    report = benchmark.generate_benchmark_report(results)
    
    # Print summary
    benchmark.print_benchmark_summary(report)
    
    # Save detailed report
    with open('mlscp_benchmark_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: mlscp_benchmark_report.json")


if __name__ == "__main__":
    asyncio.run(main())