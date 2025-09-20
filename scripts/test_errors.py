#!/usr/bin/env python3
"""Test error handling edge cases for MLSCP parser."""

from src.mlscp.core.parser import MLSCPParser
from src.mlscp.core.grammar_parser import InvalidSyntaxError, ValidationError

def test_error_handling():
    """Test various error conditions."""
    parser = MLSCPParser()
    
    test_cases = [
        ("", "Empty command"),
        ("F+", "Incomplete command"),
        ("F+ > +", "Missing target"),
        ("F+ target", "Missing action"),
        ("X+ target > + test", "Invalid operation"),
        ("F+ target > X test", "Invalid action operator"),
        ("F+ " + "x" * 51 + " > + test", "Target too long"),
        ("L? target > ln0 ?", "Invalid line number"),
        ("F+ target > + \"unclosed quote", "Malformed payload"),
        ("F+ target > + test CTX{invalid}", "Invalid context JSON"),
        ("F~ target > ln-5 ~ test", "Invalid line location"),
    ]
    
    print("🧪 Error Handling Test Suite")
    print("=" * 50)
    
    passed = 0
    for test_cmd, description in test_cases:
        try:
            result = parser.parse(test_cmd)
            print(f"❌ {description}: Expected error but got: {result}")
        except (InvalidSyntaxError, ValidationError, ValueError) as e:
            print(f"✅ {description}: {type(e).__name__}")
            passed += 1
        except Exception as e:
            print(f"⚠️  {description}: Unexpected error: {type(e).__name__}")
    
    print(f"\n📊 Results: {passed}/{len(test_cases)} tests passed")
    return passed == len(test_cases)

if __name__ == "__main__":
    test_error_handling()