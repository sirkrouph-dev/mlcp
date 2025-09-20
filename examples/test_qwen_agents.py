#!/usr/bin/env python3
# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"""
Test script to verify Qwen2 0.5B model is available and working
"""

import asyncio
import ollama
from qwen2_micro_agent import Qwen2MicroAgent


async def test_qwen2_availability():
    """Test if Qwen2 0.5B is available via Ollama"""
    print("🔍 Testing Qwen2 0.5B availability...")
    
    try:
        # Try to list available models
        models = ollama.list()
        model_names = []
        
        # Handle different response formats
        if isinstance(models, dict) and 'models' in models:
            model_names = [m.get('name', str(m)) for m in models['models']]
        else:
            model_names = [str(m) for m in models] if models else []
            
        print(f"Available models: {model_names}")
        
        # Check if qwen models are available
        qwen_models = [m for m in model_names if 'qwen' in m.lower()]
        if qwen_models:
            print(f"✅ Found Qwen models: {qwen_models}")
            
            # Check specifically for our target model
            target_models = ['qwen2.5:0.5b-instruct', 'qwen2:0.5b', 'qwen3:0.6b']
            available_target = None
            for target in target_models:
                if any(target in m for m in model_names):
                    available_target = target
                    break
            
            if available_target:
                print(f"✅ Target model available: {available_target}")
                return True
            else:
                print(f"⚠️  Qwen models found but not our target versions: {target_models}")
                return False
        else:
            print("❌ No Qwen models found")
            return False
            
    except Exception as e:
        print(f"❌ Error checking models: {e}")
        return False


async def test_simple_command_generation():
    """Test basic command generation with fallback"""
    print("\n🧪 Testing command generation...")
    
    # Create test agent
    agent = Qwen2MicroAgent("test_001", "TestBot", "file_manager", "helpful")
    
    try:
        # Test command generation
        command = await agent.generate_mlscp_command("Create a configuration file")
        print(f"Generated command: {command}")
        
        # Test command parsing
        parsed = agent.parser.parse(command)
        print(f"Parsed successfully: {parsed}")
        
        return True
        
    except Exception as e:
        print(f"❌ Command generation failed: {e}")
        return False


async def test_agent_communication():
    """Test basic agent-to-agent communication"""
    print("\n🤝 Testing agent communication...")
    
    try:
        # Create two agents
        file_agent = Qwen2MicroAgent("file_001", "FileBot", "file_manager")
        data_agent = Qwen2MicroAgent("data_001", "DataBot", "data_processor")
        
        # Test communication
        result = await data_agent.communicate_with_agent(
            file_agent, 
            "Create a data file for storing user information"
        )
        
        print(f"Communication result: {result['success']}")
        if result['success']:
            print(f"Command sent: {result['command_sent']}")
            print(f"Response: {result['response_received']}")
        
        return result['success']
        
    except Exception as e:
        print(f"❌ Agent communication failed: {e}")
        return False


async def main():
    """Run all tests"""
    print("🚀 Starting Qwen2 Micro Agent Tests")
    print("=" * 50)
    
    tests = [
        ("Qwen2 Availability", test_qwen2_availability),
        ("Command Generation", test_simple_command_generation),
        ("Agent Communication", test_agent_communication)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            success = await test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n📊 TEST SUMMARY")
    print("=" * 30)
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed ({(passed/total)*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 All tests passed! Ready for full demo.")
    else:
        print("\n⚠️  Some tests failed. Check configuration.")


if __name__ == "__main__":
    asyncio.run(main())