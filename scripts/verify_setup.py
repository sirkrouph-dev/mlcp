#!/usr/bin/env python3
"""Quick verification script for MLSCP setup."""

def main():
    print("🚀 MLSCP Setup Verification")
    print("=" * 40)
    
    try:
        # Test basic import
        from src.mlscp.core.parser import MLSCPParser
        print("✅ Core parser import successful")
        
        # Test basic parsing
        parser = MLSCPParser()
        result = parser.parse('F+ s/co > + "test code"')
        print(f"✅ Basic parsing works: {result['operation']}")
        
        # Test error handling
        from src.mlscp.core.grammar_parser import format_error_response, ERROR_CODES
        error_resp = format_error_response("syntax", "Test error")
        print(f"✅ Error handling works: {error_resp['formatted']}")
        
        # Test vocabulary (if available)
        try:
            vocab_file = ".mlscp_vocab.json"
            import os
            if os.path.exists(vocab_file):
                print(f"✅ Vocabulary file found: {vocab_file}")
            else:
                print(f"ℹ️  Vocabulary file not found (run: mlscp vocab init .)")
        except Exception as e:
            print(f"ℹ️  Vocabulary check skipped: {e}")
        
        print("\n🎉 All core functionality verified!")
        print("\nNext steps:")
        print("1. Run: pytest tests/test_grammar_validation.py -v")
        print("2. See: docs/QUICKSTART.md for full setup")
        print("3. Try: python -c \"from src.mlscp.core.parser import MLSCPParser; print('Working!')\"")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Try: pip install -e .")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()