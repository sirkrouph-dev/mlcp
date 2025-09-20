#!/usr/bin/env python3
"""Quick token efficiency analysis for MLSCP vs natural language."""

def count_tokens_simple(text: str) -> int:
    """Simple token counting (approximate GPT tokenization)."""
    # Rough approximation: 1 token per 4 characters for English
    return max(1, len(text.replace(' ', '')) // 3)

def analyze_token_efficiency():
    """Analyze MLSCP vs natural language token efficiency."""
    
    test_cases = [
        {
            "task": "Add retry logic to line 47 in config file",
            "natural": "Add retry logic function to line 47 in the source config.py file with error handling",
            "mlscp": 'F+ s/c > ln47 + "retry_logic()"'
        },
        {
            "task": "Modify database configuration", 
            "natural": "Modify the database configuration variable from localhost to production server",
            "mlscp": 'V~ db/cfg > ~ "prod-server"'
        },
        {
            "task": "Query specific lines",
            "natural": "Query lines 1 through 50 in the main module to understand the code structure",
            "mlscp": 'L? s/m > ln1-50'
        },
        {
            "task": "Add function with context",
            "natural": "Add a new function after the main function in config.py for refactoring purposes with high priority",
            "mlscp": 'F+ s/c > pt"def main" + "new_function()" CTX{"intent":"refactor","priority":"high"}'
        },
        {
            "task": "Complex conditional logic",
            "natural": "Add complex conditional logic with comparison operators to line 1 in config file",
            "mlscp": 'F+ s/c > ln1 + "if x > 5 and y < 10: print(\'Hello\')"'
        }
    ]
    
    print("🔍 MLSCP Token Efficiency Analysis")
    print("=" * 60)
    
    total_natural = 0
    total_mlscp = 0
    
    for i, case in enumerate(test_cases, 1):
        natural_tokens = count_tokens_simple(case["natural"])
        mlscp_tokens = count_tokens_simple(case["mlscp"])
        reduction = ((natural_tokens - mlscp_tokens) / natural_tokens) * 100
        
        total_natural += natural_tokens
        total_mlscp += mlscp_tokens
        
        print(f"\nTest Case {i}: {case['task']}")
        print(f"Natural: {case['natural']}")
        print(f"  Tokens: {natural_tokens}")
        print(f"MLSCP: {case['mlscp']}")
        print(f"  Tokens: {mlscp_tokens}")
        print(f"  Reduction: {reduction:.1f}%")
    
    overall_reduction = ((total_natural - total_mlscp) / total_natural) * 100
    
    print(f"\n📊 Overall Results:")
    print(f"Total Natural Tokens: {total_natural}")
    print(f"Total MLSCP Tokens: {total_mlscp}")
    print(f"Overall Reduction: {overall_reduction:.1f}%")
    
    if overall_reduction >= 70:
        print("✅ Token efficiency claim verified (>70% reduction)")
    else:
        print("❌ Token efficiency claim not met (<70% reduction)")
    
    return overall_reduction

if __name__ == "__main__":
    analyze_token_efficiency()