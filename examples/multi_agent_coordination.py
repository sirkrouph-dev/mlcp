#!/usr/bin/env python3
"""
MLSCP Multi-Agent Coordination Example

Demonstrates realistic agent-to-agent communication using MLSCP commands.
Shows actual token efficiency in a multi-agent scenario.
"""

from src.mlscp.core.parser import MLSCPParser
from src.mlscp.core.vocabulary import MLSCPVocabulary
import json

def setup_example_vocabulary():
    """Set up example project vocabulary."""
    # Simulate a project structure
    example_files = [
        "src/api/auth.py",
        "src/api/routes.py", 
        "src/models/user.py",
        "src/models/session.py",
        "src/utils/crypto.py",
        "src/utils/validation.py",
        "tests/test_auth.py",
        "tests/test_routes.py",
        "config/database.py",
        "config/settings.py"
    ]
    
    vocab = MLSCPVocabulary(".")
    
    # Generate abbreviations manually for this example
    vocabulary = {
        "src/api/auth.py": "sa/a",
        "src/api/routes.py": "sa/r", 
        "src/models/user.py": "sm/u",
        "src/models/session.py": "sm/s",
        "src/utils/crypto.py": "su/c",
        "src/utils/validation.py": "su/v",
        "tests/test_auth.py": "t/ta",
        "tests/test_routes.py": "t/tr",
        "config/database.py": "c/d",
        "config/settings.py": "c/s"
    }
    
    return vocabulary

def agent_coordination_scenario():
    """Demonstrate multi-agent coordination using MLSCP."""
    
    print("🤖 MLSCP Multi-Agent Coordination Example")
    print("=" * 60)
    print("Scenario: Two agents coordinating authentication system refactor")
    print()
    
    vocabulary = setup_example_vocabulary()
    parser = MLSCPParser()
    
    # Agent 1: Security Agent - focuses on authentication
    # Agent 2: API Agent - focuses on route handling
    
    conversations = [
        {
            "agent": "Security Agent", 
            "task": "Add new JWT validation function to auth module",
            "natural": "Add a new JWT validation function called validate_token to the authentication module at line 45 with proper error handling and token expiry checking for security purposes",
            "mlscp": 'F+ sa/a > ln45 + "def validate_token(token): # JWT validation with expiry" CTX{"agent":"security","intent":"auth_refactor","priority":"high"}'
        },
        {
            "agent": "API Agent",
            "task": "Update routes to use new validation",
            "natural": "Update the routes module to import and use the new validate_token function from the auth module, replacing the old validation method on lines 12-15",
            "mlscp": 'F~ sa/r > ln12-15 ~ "from .auth import validate_token; @auth_required" CTX{"agent":"api","depends_on":"security_agent","ref":"sa/a:ln45"}'
        },
        {
            "agent": "Security Agent",
            "task": "Add crypto utility for token signing",
            "natural": "Add a new cryptographic utility function for signing tokens with RSA-256 algorithm to the crypto utils module",
            "mlscp": 'F+ su/c > + "def sign_token(payload): # RSA-256 token signing" CTX{"agent":"security","intent":"crypto_enhancement"}'
        },
        {
            "agent": "API Agent", 
            "task": "Query user model for token fields",
            "natural": "Query the user model to understand the current token-related fields and their structure for integration planning",
            "mlscp": 'M? sm/u CTX{"agent":"api","intent":"schema_analysis","for":"token_integration"}'
        },
        {
            "agent": "Security Agent",
            "task": "Update configuration for new auth",
            "natural": "Update the settings configuration to include new authentication parameters including token expiry time and algorithm settings",
            "mlscp": 'V+ c/s > + "JWT_EXPIRY=3600;JWT_ALGORITHM=RS256" CTX{"agent":"security","intent":"config_update","affects":["sa/a","su/c"]}'
        }
    ]
    
    total_natural_chars = 0
    total_mlscp_chars = 0
    
    for i, conv in enumerate(conversations, 1):
        print(f"Step {i}: {conv['agent']}")
        print(f"Task: {conv['task']}")
        print()
        print(f"Natural Language:")
        print(f"  \"{conv['natural']}\"")
        print(f"  Characters: {len(conv['natural'])}")
        print()
        print(f"MLSCP Command:")
        print(f"  {conv['mlscp']}")
        print(f"  Characters: {len(conv['mlscp'])}")
        
        # Parse and validate the MLSCP command
        try:
            parsed = parser.parse(conv['mlscp'])
            print(f"  ✅ Valid MLSCP syntax")
            if 'context' in parsed:
                print(f"  📋 Context: {json.dumps(parsed['context'], separators=(',', ':'))}")
        except Exception as e:
            print(f"  ❌ Parse error: {e}")
        
        reduction = ((len(conv['natural']) - len(conv['mlscp'])) / len(conv['natural'])) * 100
        print(f"  📊 Character reduction: {reduction:.1f}%")
        print()
        
        total_natural_chars += len(conv['natural'])
        total_mlscp_chars += len(conv['mlscp'])
    
    # Overall analysis
    overall_reduction = ((total_natural_chars - total_mlscp_chars) / total_natural_chars) * 100
    
    print("📊 COORDINATION ANALYSIS")
    print("=" * 40)
    print(f"Total Natural Language Characters: {total_natural_chars}")
    print(f"Total MLSCP Characters: {total_mlscp_chars}")
    print(f"Overall Reduction: {overall_reduction:.1f}%")
    print()
    
    # Agent coordination benefits
    print("🤝 AGENT COORDINATION BENEFITS")
    print("=" * 40)
    print("✅ Deterministic parsing - no ambiguity between agents")
    print("✅ Context blocks enable coordination metadata")
    print("✅ File abbreviations provide consistent references")
    print("✅ Structured format enables automated processing")
    print("✅ Error handling prevents miscommunication")
    print()
    
    # Vocabulary mapping
    print("📚 VOCABULARY MAPPINGS")
    print("=" * 30)
    for full_path, abbrev in vocabulary.items():
        print(f"{abbrev:8} → {full_path}")
    print()
    
    return overall_reduction

def compare_with_json_rpc():
    """Compare MLSCP with traditional JSON-RPC for agent communication."""
    
    print("🔄 MLSCP vs JSON-RPC Comparison")
    print("=" * 50)
    
    task = "Add function to auth module at line 45"
    
    json_rpc = {
        "jsonrpc": "2.0",
        "method": "file_operation",
        "params": {
            "operation": "add",
            "file_path": "src/api/auth.py",
            "location": {"line": 45},
            "content": "def validate_token(token): # JWT validation",
            "context": {
                "agent": "security",
                "intent": "auth_refactor", 
                "priority": "high"
            }
        },
        "id": 1
    }
    
    mlscp = 'F+ sa/a > ln45 + "def validate_token(token): # JWT validation" CTX{"agent":"security","intent":"auth_refactor","priority":"high"}'
    
    json_str = json.dumps(json_rpc, separators=(',', ':'))
    
    print(f"JSON-RPC:")
    print(f"  {json_str}")
    print(f"  Characters: {len(json_str)}")
    print()
    print(f"MLSCP:")
    print(f"  {mlscp}")
    print(f"  Characters: {len(mlscp)}")
    print()
    
    reduction = ((len(json_str) - len(mlscp)) / len(json_str)) * 100
    print(f"📊 MLSCP vs JSON-RPC reduction: {reduction:.1f}%")

if __name__ == "__main__":
    reduction = agent_coordination_scenario()
    print()
    compare_with_json_rpc()
    print()
    
    if reduction >= 40:
        print("✅ Realistic token efficiency demonstrated")
    else:
        print("❌ Token efficiency below expectations")