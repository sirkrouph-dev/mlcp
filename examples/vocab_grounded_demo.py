#!/usr/bin/env python3
# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"""
🚀 MLSCP Protocol - Complete Demo with Vocabulary Integration

This demonstration showcases:
- Qwen2 micro-agents using generated vocabulary for grounding
- Real protocol communication between agents
- Performance benchmarking with vocabulary compression
- End-to-end workflow validation

Key Features Tested:
- Vocabulary-based command generation
- Agent-to-agent MLSCP communication
- Token efficiency with abbreviations
- Real-time protocol validation
"""

import asyncio
import json
import time
from datetime import datetime
from typing import Dict, Any, List

from mlscp.core.vocabulary import MLSCPVocabulary
from mlscp.core.parser import MLSCPParser
from mlscp.agents.qwen_micro import Qwen2MicroAgent
from mlscp.tools.benchmark import MLSCPBenchmark


class VocabularyGroundedDemo:
    """
    Demonstration of MLSCP with vocabulary-grounded agents
    """
    
    def __init__(self):
        self.vocabulary = MLSCPVocabulary(".")
        self.parser = MLSCPParser()
        self.benchmark = MLSCPBenchmark()
        
        # Load vocabulary for grounding
        vocab_dict = self.vocabulary.list_vocabulary()
        print(f"📚 Loaded vocabulary with {len(vocab_dict)} abbreviations")
        
        # Create specialized agents with vocabulary awareness
        self.file_agent = Qwen2MicroAgent(
            "file_001", 
            "FileBot", 
            "file_manager"
        )
        
        self.data_agent = Qwen2MicroAgent(
            "data_001", 
            "DataBot", 
            "data_processor"
        )
        
        self.monitor_agent = Qwen2MicroAgent(
            "monitor_001", 
            "MonitorBot", 
            "system_monitor"
        )
        
        self.agents = [self.file_agent, self.data_agent, self.monitor_agent]
        
        # Inject vocabulary knowledge into all agents
        vocab_knowledge = {
            "vocabulary_abbreviations": vocab_dict,
            "vocabulary_stats": self.vocabulary.stats(),
            "grounding_context": "Use abbreviations from vocabulary when generating MLSCP commands"
        }
        
        for agent in self.agents:
            agent.knowledge_base.update(vocab_knowledge)
        
        # Demo scenarios with vocabulary-specific tasks
        # Dynamically fetch abbreviations for scenario to guarantee match
        parser_abbrev = vocab_dict.get("src/mlscp/core/parser.py", "s/m/c/p")
        examples_abbrev = vocab_dict.get("examples/comprehensive_demo.py", "e/cd")
        test_abbrev = vocab_dict.get("tests/test_smoke_and_agent.py", "t/tsaa")

        self.scenarios = [
            {
                "name": "File Operations with Vocabulary",
                "description": "Agents coordinate file operations using abbreviated paths",
                "tasks": [
                    ("FileBot", f"Create a parser utility at {parser_abbrev}"),
                    ("DataBot", f"Process data using {examples_abbrev} for examples"),
                    ("MonitorBot", f"Monitor changes in {test_abbrev} test file")
                ]
            },
            {
                "name": "Cross-Agent Data Flow",
                "description": "Complex workflow using vocabulary abbreviations",
                "tasks": [
                    ("DataBot", "Analyze configuration from s/m/c/gp"),
                    ("FileBot", "Update benchmark results in s/m/t/b"),
                    ("MonitorBot", "Validate agent communication in s/m/a/c")
                ]
            },
            {
                "name": "Stress Test with Abbreviations",
                "description": "High-frequency commands using vocabulary shortcuts",
                "tasks": [
                    ("FileBot", f"Batch process files: {', '.join(list(vocab_dict.values())[:5])}"),
                    ("DataBot", "Generate reports for all abbreviated paths"),
                    ("MonitorBot", "Track performance across all vocabulary entries")
                ]
            }
        ]
    
    async def demonstrate_vocabulary_usage(self):
        """Show how agents use vocabulary for grounding"""
        print("\n🔤 Vocabulary Grounding Demonstration")
        print("=" * 50)
        
        # Show vocabulary stats
        stats = self.vocabulary.stats()
        print(f"📊 Vocabulary Statistics:")
        print(f"   • Total files: {stats['total_files']}")
        print(f"   • Compression: {stats['avg_compression']}%")
        print(f"   • Collision rate: {stats['collision_rate']}%")
        
        # Demonstrate abbreviation lookup
        test_abbreviations = ["s/m/c/p", "e/cd", "s/m/t/b"]
        print(f"\n🔍 Abbreviation Lookup Examples:")
        
        for abbrev in test_abbreviations:
            full_path = self.vocabulary.get_file_path(abbrev)
            print(f"   • {abbrev:12} → {full_path}")
        
        # Show reverse lookup
        test_paths = ["src/mlscp/core/parser.py", "examples/comprehensive_demo.py"]
        print(f"\n🔄 Reverse Lookup Examples:")
        
        for path in test_paths:
            abbrev = self.vocabulary.get_abbreviation(path.replace('/', '\\'))
            if not abbrev:
                abbrev = self.vocabulary.get_abbreviation(path)
            print(f"   • {path} → {abbrev}")
    
    async def run_vocabulary_scenario(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a scenario using vocabulary-grounded commands"""
        print(f"\n📋 Running Scenario: {scenario['name']}")
        print(f"Description: {scenario['description']}")
        print("-" * 40)
        
        scenario_start = time.time()
        results = []
        
        for agent_name, task in scenario['tasks']:
            # Find the agent
            agent = next((a for a in self.agents if a.name == agent_name), None)
            if not agent:
                continue
            
            print(f"\n🤖 {agent_name}: {task}")
            
            # Generate MLSCP command with vocabulary awareness
            command_start = time.time()
            
            try:
                # Agent generates command using vocabulary knowledge
                command = await agent.generate_mlscp_command(task)
                command_time = time.time() - command_start
                
                print(f"   💬 Generated: {command}")
                
                # Parse and validate command
                parse_start = time.time()
                parsed = self.parser.parse(command)
                parse_time = time.time() - parse_start
                
                print(f"   ✅ Parsed: {parsed.get('operation', 'unknown')} {parsed.get('target', 'unknown')}")
                
                # Simulate execution
                exec_start = time.time()
                await asyncio.sleep(0.1)  # Simulate processing
                exec_time = time.time() - exec_start
                
                results.append({
                    "agent": agent_name,
                    "task": task,
                    "command": command,
                    "success": True,
                    "command_gen_time": command_time,
                    "parse_time": parse_time,
                    "execution_time": exec_time
                })
                
                print(f"   ⏱️  Times: Gen={command_time:.3f}s, Parse={parse_time:.3f}s, Exec={exec_time:.3f}s")
                
            except Exception as e:
                print(f"   ❌ Error: {e}")
                results.append({
                    "agent": agent_name,
                    "task": task,
                    "command": None,
                    "success": False,
                    "error": str(e)
                })
        
        scenario_time = time.time() - scenario_start
        
        # Calculate scenario metrics
        successful_tasks = sum(1 for r in results if r['success'])
        total_tasks = len(results)
        
        return {
            "scenario": scenario['name'],
            "total_tasks": total_tasks,
            "successful_tasks": successful_tasks,
            "success_rate": successful_tasks / total_tasks if total_tasks > 0 else 0,
            "total_time": scenario_time,
            "results": results
        }
    
    async def run_performance_benchmark(self):
        """Run comprehensive performance benchmark with vocabulary"""
        print("\n🏆 Performance Benchmark with Vocabulary")
        print("=" * 50)
        
        # Generate test commands using vocabulary
        vocab_dict = self.vocabulary.list_vocabulary()
        test_commands = []
        
        # Create realistic MLSCP commands using actual abbreviations
        operations = ["F+", "F~", "V+", "L+"]
        
        for i, (full_path, abbrev) in enumerate(list(vocab_dict.items())[:10]):
            operation = operations[i % len(operations)]
            command = f"{operation} {abbrev} + 'test content {i}'"
            test_commands.append(command)
        
        print(f"🧪 Testing {len(test_commands)} vocabulary-based commands")
        
        # Benchmark parsing
        benchmark_start = time.time()
        parse_times = []
        
        for command in test_commands:
            start = time.time()
            try:
                parsed = self.parser.parse(command)
                parse_time = time.time() - start
                parse_times.append(parse_time)
            except Exception as e:
                print(f"   ⚠️  Parse error for '{command}': {e}")
        
        total_benchmark_time = time.time() - benchmark_start
        
        # Calculate metrics
        avg_parse_time = sum(parse_times) / len(parse_times) if parse_times else 0
        
        # Calculate compression benefits
        original_chars = sum(len(path) for path in vocab_dict.keys())
        abbreviated_chars = sum(len(abbrev) for abbrev in vocab_dict.values())
        compression_ratio = 1 - (abbreviated_chars / original_chars)
        
        print(f"\n📊 Benchmark Results:")
        print(f"   • Commands tested: {len(test_commands)}")
        print(f"   • Successful parses: {len(parse_times)}")
        print(f"   • Average parse time: {avg_parse_time:.4f}s")
        print(f"   • Total benchmark time: {total_benchmark_time:.3f}s")
        print(f"   • Vocabulary compression: {compression_ratio:.1%}")
        print(f"   • Character savings: {original_chars - abbreviated_chars} chars")
        
        return {
            "commands_tested": len(test_commands),
            "successful_parses": len(parse_times),
            "avg_parse_time": avg_parse_time,
            "total_time": total_benchmark_time,
            "compression_ratio": compression_ratio,
            "character_savings": original_chars - abbreviated_chars
        }
    
    async def demonstrate_agent_communication(self):
        """Show agents communicating using vocabulary"""
        print("\n🤝 Agent Communication with Vocabulary")
        print("=" * 50)
        
        # Get some actual abbreviations for realistic communication
        vocab_dict = self.vocabulary.list_vocabulary()
        parser_abbrev = None
        benchmark_abbrev = None
        
        for path, abbrev in vocab_dict.items():
            if 'parser.py' in path:
                parser_abbrev = abbrev
            elif 'benchmark.py' in path:
                benchmark_abbrev = abbrev
        
        if not parser_abbrev or not benchmark_abbrev:
            print("⚠️  Required abbreviations not found in vocabulary")
            return
        
        print(f"Using abbreviations: {parser_abbrev} (parser), {benchmark_abbrev} (benchmark)")
        
        # Scenario: DataBot asks FileBot to modify parser, then asks MonitorBot to benchmark
        try:
            # Step 1: DataBot → FileBot
            print(f"\n1️⃣  DataBot → FileBot: Modify parser")
            result1 = await self.data_agent.communicate_with_agent(
                self.file_agent,
                f"Update the parser file at {parser_abbrev} with new validation logic"
            )
            
            if result1['success']:
                print(f"   ✅ Command sent: {result1['command_sent']}")
                print(f"   📨 Response: {result1['response_received']}")
            
            # Step 2: DataBot → MonitorBot  
            print(f"\n2️⃣  DataBot → MonitorBot: Run benchmark")
            result2 = await self.data_agent.communicate_with_agent(
                self.monitor_agent,
                f"Execute benchmark analysis using {benchmark_abbrev} on the updated parser"
            )
            
            if result2['success']:
                print(f"   ✅ Command sent: {result2['command_sent']}")
                print(f"   📨 Response: {result2['response_received']}")
            
            # Summary
            print(f"\n📊 Communication Summary:")
            print(f"   • Total interactions: 2")
            print(f"   • Successful: {sum([result1['success'], result2['success']])}")
            print(f"   • Vocabulary usage: {parser_abbrev}, {benchmark_abbrev}")
            
        except Exception as e:
            print(f"❌ Communication error: {e}")
    
    async def run_complete_demo(self):
        """Execute the complete demonstration"""
        print("🚀 MLSCP Vocabulary-Grounded Protocol Demonstration")
        print("=" * 70)
        print(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        demo_start = time.time()
        
        # 1. Show vocabulary grounding
        await self.demonstrate_vocabulary_usage()
        
        # 2. Run scenarios
        scenario_results = []
        for scenario in self.scenarios:
            result = await self.run_vocabulary_scenario(scenario)
            scenario_results.append(result)
            
            print(f"\n✅ Scenario '{result['scenario']}' completed:")
            print(f"   Success rate: {result['success_rate']:.1%} ({result['successful_tasks']}/{result['total_tasks']})")
            print(f"   Duration: {result['total_time']:.2f}s")
        
        # 3. Performance benchmark
        benchmark_results = await self.run_performance_benchmark()
        
        # 4. Agent communication demo
        await self.demonstrate_agent_communication()
        
        demo_duration = time.time() - demo_start
        
        # Final summary
        print(f"\n🎯 DEMONSTRATION COMPLETE")
        print("=" * 50)
        
        total_tasks = sum(r['total_tasks'] for r in scenario_results)
        total_successful = sum(r['successful_tasks'] for r in scenario_results)
        overall_success_rate = total_successful / total_tasks if total_tasks > 0 else 0
        
        print(f"📊 Overall Results:")
        print(f"   • Demo duration: {demo_duration:.2f}s")
        print(f"   • Scenarios run: {len(scenario_results)}")
        print(f"   • Total tasks: {total_tasks}")
        print(f"   • Success rate: {overall_success_rate:.1%}")
        print(f"   • Vocabulary compression: {benchmark_results['compression_ratio']:.1%}")
        print(f"   • Average parse time: {benchmark_results['avg_parse_time']:.4f}s")
        
        # Save detailed results
        results_file = f"vocabulary_demo_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        detailed_results = {
            "demo_info": {
                "timestamp": datetime.now().isoformat(),
                "duration": demo_duration,
                "vocabulary_stats": self.vocabulary.stats()
            },
            "scenario_results": scenario_results,
            "benchmark_results": benchmark_results
        }
        
        with open(results_file, 'w') as f:
            json.dump(detailed_results, f, indent=2)
        
        print(f"📄 Detailed results saved to: {results_file}")
        
        if overall_success_rate >= 0.8:
            print(f"\n🎉 SUCCESS: Vocabulary-grounded MLSCP protocol working excellently!")
        else:
            print(f"\n⚠️  PARTIAL SUCCESS: Some issues detected, check logs for details.")


async def main():
    """Main entry point"""
    demo = VocabularyGroundedDemo()
    await demo.run_complete_demo()


if __name__ == "__main__":
    asyncio.run(main())