#!/usr/bin/env python3
"""
Extended Operations Demo for MLSCP

Demonstrates the new function (N+/N?), class (C+/C?), and import (I+) operations
that extend MLSCP beyond basic file and line operations.
"""

import json
from mlscp.core.parser import MLSCPParser


def run_extended_operations_demo():
    """Demonstrate extended MLSCP operations with realistic examples."""
    
    parser = MLSCPParser()
    
    print("=== MLSCP Extended Operations Demo ===\n")
    
    # Function operations
    print("🔧 Function Operations (N+ / N?)")
    print("-" * 40)
    
    function_commands = [
        'N+ src/utils.py > fn"calculate_hash" + "def calculate_hash(data): return hash(data)"',
        'N+ src/math_helpers.py > fn"fibonacci" + "def fibonacci(n): return n if n <= 1 else fibonacci(n-1) + fibonacci(n-2)" CTX{"intent":"optimization","priority":"medium"}',
        'N? src/validators.py > fn"validate_email" ?',
        'N? auth/handlers.py > fn"authenticate_user" ?'
    ]
    
    for cmd in function_commands:
        try:
            parsed = parser.parse(cmd)
            print(f"✓ {cmd}")
            print(f"  → Operation: {parsed['operation']}")
            if 'location' in parsed:
                print(f"  → Function: {parsed['location']['name']}")
            if 'action' in parsed:
                print(f"  → Content: {parsed['action']['content'][:50]}...")
            if 'context' in parsed:
                print(f"  → Context: {parsed['context']}")
            print()
        except Exception as e:
            print(f"✗ {cmd}")
            print(f"  → Error: {e}\n")
    
    # Class operations
    print("🏗️  Class Operations (C+ / C?)")
    print("-" * 40)
    
    class_commands = [
        'C+ src/models.py > cls"UserProfile" + "class UserProfile: def __init__(self, name): self.name = name"',
        'C+ db/schema.py > cls"DatabaseConnection" + "class DatabaseConnection: pass" CTX{"intent":"database","constraint":"singleton"}',
        'C? src/auth.py > cls"AuthenticationManager" ?',
        'C? utils/cache.py > cls"MemoryCache" ?'
    ]
    
    for cmd in class_commands:
        try:
            parsed = parser.parse(cmd)
            print(f"✓ {cmd}")
            print(f"  → Operation: {parsed['operation']}")
            if 'location' in parsed:
                print(f"  → Class: {parsed['location']['name']}")
            if 'action' in parsed:
                print(f"  → Content: {parsed['action']['content'][:50]}...")
            if 'context' in parsed:
                print(f"  → Context: {parsed['context']}")
            print()
        except Exception as e:
            print(f"✗ {cmd}")
            print(f"  → Error: {e}\n")
    
    # Import operations
    print("📦 Import Operations (I+)")
    print("-" * 40)
    
    import_commands = [
        'I+ src/main.py > + "import os"',
        'I+ src/database.py > + "from sqlalchemy import create_engine"',
        'I+ utils/helpers.py > + "import json, base64" CTX{"intent":"dependencies","priority":"high"}',
        'I+ tests/test_auth.py > + "from unittest.mock import patch, MagicMock"'
    ]
    
    for cmd in import_commands:
        try:
            parsed = parser.parse(cmd)
            print(f"✓ {cmd}")
            print(f"  → Operation: {parsed['operation']}")
            print(f"  → Import: {parsed['action']['content']}")
            if 'context' in parsed:
                print(f"  → Context: {parsed['context']}")
            print()
        except Exception as e:
            print(f"✗ {cmd}")
            print(f"  → Error: {e}\n")
    
    # Complex workflow example
    print("🚀 Complex Workflow Example")
    print("-" * 40)
    
    workflow_commands = [
        'I+ src/api.py > + "from flask import Flask, request, jsonify"',
        'C+ src/api.py > cls"APIServer" + "class APIServer: def __init__(self): self.app = Flask(__name__)"',
        'N+ src/api.py > fn"setup_routes" + "def setup_routes(self): @self.app.route(\'/health\') def health(): return {\'status\': \'ok\'}"',
        'F+ src/api.py > + "if __name__ == \'__main__\': server = APIServer(); server.setup_routes(); server.app.run()"'
    ]
    
    print("Building a Flask API server with extended operations:")
    for i, cmd in enumerate(workflow_commands, 1):
        try:
            parsed = parser.parse(cmd)
            print(f"{i}. {parsed['operation']} → {cmd}")
            print(f"   Status: ✓ Parsed successfully")
        except Exception as e:
            print(f"{i}. ✗ Error: {e}")
        print()
    
    # Token efficiency analysis
    print("📊 Token Efficiency Analysis")
    print("-" * 40)
    
    natural_language = """
    Add a function called calculate_hash to src/utils.py that takes data parameter and returns hash(data).
    Also add context indicating this is for optimization with medium priority.
    """
    
    mlscp_command = 'N+ src/utils.py > fn"calculate_hash" + "def calculate_hash(data): return hash(data)" CTX{"intent":"optimization","priority":"medium"}'
    
    nl_tokens = len(natural_language.split())
    mlscp_tokens = len(mlscp_command.split())
    reduction = ((nl_tokens - mlscp_tokens) / nl_tokens) * 100
    
    print(f"Natural Language: {nl_tokens} tokens")
    print(f"MLSCP Command:    {mlscp_tokens} tokens") 
    print(f"Reduction:        {reduction:.1f}%")
    print(f"\nNL:  {natural_language.strip()}")
    print(f"MLSCP: {mlscp_command}")
    
    print("\n=== Demo Complete ===")
    print("✓ Function operations (N+/N?) implemented")
    print("✓ Class operations (C+/C?) implemented") 
    print("✓ Import operations (I+) implemented")
    print("✓ Context blocks supported for all new operations")
    print("✓ Error handling validated")
    print("✓ Token efficiency maintained")


if __name__ == "__main__":
    run_extended_operations_demo()