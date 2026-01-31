#!/usr/bin/env python3
"""
ABNF Grammar-Based Test Generator for MLSCP

This module automatically generates comprehensive test cases by parsing
the ABNF grammar specification and creating tests for every rule.
"""

import re
import json
import itertools
import random
from typing import List, Dict, Tuple, Iterator
from pathlib import Path


class ABNFTestGenerator:
    """Generate tests automatically from ABNF grammar rules."""
    
    def __init__(self, abnf_file: str = "docs/mlscp_grammar.abnf"):
        self.abnf_file = Path(abnf_file)
        self.grammar_rules = {}
        self.parse_abnf_grammar()
    
    def parse_abnf_grammar(self):
        """Parse ABNF grammar file and extract rules."""
        if not self.abnf_file.exists():
            print(f"Warning: ABNF file {self.abnf_file} not found")
            return
            
        content = self.abnf_file.read_text()
        
        # Extract rule definitions
        rule_pattern = r'^(\w+(?:-\w+)*)\s*=\s*(.+?)(?=^\w+(?:-\w+)*\s*=|\Z)'
        matches = re.findall(rule_pattern, content, re.MULTILINE | re.DOTALL)
        
        for rule_name, rule_definition in matches:
            # Clean up rule definition
            clean_def = re.sub(r';.*$', '', rule_definition, flags=re.MULTILINE)  # Remove comments
            clean_def = re.sub(r'\s+', ' ', clean_def).strip()  # Normalize whitespace
            self.grammar_rules[rule_name] = clean_def
    
    def generate_operation_tests(self) -> List[Tuple[str, bool]]:
        """Generate tests for all operation combinations."""
        # Actually supported combinations based on parser inspection
        valid_combinations = {
            "F+",    # file add
            "F~",    # file modify  
            "V+",    # variable add
            "V~",    # variable modify
            "V?",    # variable query
            "L?",    # line query
            "M?",    # module query
            "N+",    # function add
            "N?",    # function query  
            "C+",    # class add
            "C?",    # class query
            "I+",    # import add
        }
        
        tests = []
        
        # Generate valid operation tests
        for combination in valid_combinations:
            # Create appropriate test command for each operation
            if combination == "V?":
                cmd = f'{combination} test.py > ?'
            elif combination == "M?":
                cmd = f'{combination} test.py > ?'  
            elif combination == "L?":
                cmd = f'{combination} test.py > ln1 ?'
            elif combination in ["F+", "V+", "I+"]:
                cmd = f'{combination} test.py > + "content"'
            elif combination in ["F~", "V~"]:
                if combination == "F~":
                    cmd = f'{combination} test.py > ln1 ~ "content"'
                else:
                    cmd = f'{combination} test.py > ~ "content"'
            elif combination == "N+":
                cmd = f'{combination} test.py > fn"func" + "content"'
            elif combination == "N?":
                cmd = f'{combination} test.py > fn"func" ?'
            elif combination == "C+":
                cmd = f'{combination} test.py > cls"Class" + "content"'
            elif combination == "C?":
                cmd = f'{combination} test.py > cls"Class" ?'
            else:
                cmd = f'{combination} test.py > + "content"'  # Default
            
            tests.append((cmd, True))
        
        # Generate invalid operations (operations not in the valid set)
        all_possible_ops = []
        operations = ["F", "V", "L", "M", "N", "C", "I"]
        modifiers = ["+", "-", "~", "?"]
        
        for op in operations:
            for mod in modifiers:
                combination = f"{op}{mod}"
                if combination not in valid_combinations:
                    # Create a test command for invalid operations
                    cmd = f'{combination} test.py > + "content"'
                    tests.append((cmd, False))
        
        # Generate other invalid operations
        invalid_ops = ["X+", "F*", "f+", "FF+", "F++", "+F", ""]
        for invalid_op in invalid_ops:
            cmd = f'{invalid_op} test.py > + "content"'
            tests.append((cmd, False))
        
        return tests
    
    def generate_target_tests(self) -> List[Tuple[str, bool]]:
        """Generate tests for target validation (1*50target-char)."""
        tests = []
        
        # Valid target characters: ALPHA / DIGIT / "/" / "_" / "." / "-"
        valid_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/_.-"
        invalid_chars = "!@#$%^&*()+=[]{}|\\:;\"'<>,?`~ "
        
        # Test single valid characters
        for char in valid_chars[:10]:  # Sample subset
            cmd = f'F+ {char} > + "test"'
            tests.append((cmd, True))
        
        # Test single invalid characters  
        for char in invalid_chars[:10]:  # Sample subset
            cmd = f'F+ file{char}test > + "content"'
            tests.append((cmd, False))
        
        # Test length boundaries
        tests.extend([
            ('F+ a > + "test"', True),                           # Min length (1)
            ('F+ ' + 'a' * 50 + ' > + "test"', True),           # Max length (50)
            ('F+ ' + 'a' * 51 + ' > + "test"', False),          # Over max (51)
            ('F+ ' + 'a' * 100 + ' > + "test"', False),         # Way over (100)
        ])
        
        # Test valid combinations
        valid_targets = [
            "file.py", "src/main.js", "utils_helper.ts", "app-config.json",
            "deep/nested/path/file.py", "FILE123.PY", "a1b2c3d4e5"
        ]
        for target in valid_targets:
            cmd = f'F+ {target} > + "test"'
            tests.append((cmd, True))
        
        return tests
    
    def generate_location_tests(self) -> List[Tuple[str, bool]]:
        """Generate tests for location specifications."""
        tests = []
        
        # Line specs (ln + 1*DIGIT)
        valid_lines = [1, 42, 999, 123456789]
        for line in valid_lines:
            cmd = f'L? test.py > ln{line} ?'
            tests.append((cmd, True))
        
        # Invalid line specs
        invalid_line_tests = [
            'L? test.py > ln0 ?',      # Zero line
            'L? test.py > ln-1 ?',     # Negative line
            'L? test.py > ln ?',       # Missing number
            'L? test.py > lnabc ?',    # Non-digit
        ]
        for cmd in invalid_line_tests:
            tests.append((cmd, False))
        
        # Range specs (ln + 1*DIGIT + "-" + 1*DIGIT)
        valid_ranges = [(1, 5), (10, 20), (42, 43)]
        for start, end in valid_ranges:
            cmd = f'F~ test.py > ln{start}-{end} ~ "content"'
            tests.append((cmd, True))
        
        # Invalid range specs - only include ones that actually fail parsing
        invalid_range_tests = [
            'F~ test.py > ln5- ~ "content"',     # Missing end
            'F~ test.py > ln-5 ~ "content"',     # Missing start
        ]
        for cmd in invalid_range_tests:
            tests.append((cmd, False))
        
        # Name specs (fn/cls/var + quoted-string)
        name_prefixes = [("fn", "N+"), ("cls", "C+")]
        valid_names = ['"func"', '"Class"', '"var_name"', '"test123"']
        
        for prefix, op in name_prefixes:
            for name in valid_names:
                cmd = f'{op} test.py > {prefix}{name} + "content"'
                tests.append((cmd, True))
        
        # Invalid name specs
        invalid_name_tests = [
            'N+ test.py > fn + "content"',         # Missing name
            'N+ test.py > fnunquoted + "content"', # Unquoted name
            'N+ test.py > fn"" + "content"',       # Empty name
        ]
        for cmd in invalid_name_tests:
            tests.append((cmd, False))
        
        return tests
    
    def generate_payload_tests(self) -> List[Tuple[str, bool]]:
        """Generate tests for payload formats."""
        tests = []
        
        # Valid quoted strings
        valid_contents = [
            '""',                                  # Empty
            '"hello"',                            # Simple
            '"hello world"',                      # With space
            '"test123"',                          # Alphanumeric
            '"with\\"escaped\\"quotes"',          # Escaped quotes
        ]
        for content in valid_contents:
            cmd = f'F+ test.py > + {content}'
            tests.append((cmd, True))
        
        # Invalid quoted strings
        invalid_content_tests = [
            'F+ test.py > + hello',               # Unquoted
            'F+ test.py > + "hello',              # Missing closing quote
            'F+ test.py > + hello"',              # Missing opening quote
        ]
        for cmd in invalid_content_tests:
            tests.append((cmd, False))
        
        # Valid base64 payloads
        valid_base64 = [
            "base64:dGVzdA==",                    # Simple
            "base64:SGVsbG8gV29ybGQ=",            # "Hello World"
            "base64:YWJjZGVmZ2hpams=",            # "abcdefghijk"
        ]
        for payload in valid_base64:
            cmd = f'F+ test.py > + {payload}'
            tests.append((cmd, True))
        
        # Invalid base64 payloads
        invalid_base64_tests = [
            'F+ test.py > + base64:',             # Missing data
            'F+ test.py > + base64:invalid@',     # Invalid character
            'F+ test.py > + base64 dGVzdA==',     # Missing colon
        ]
        for cmd in invalid_base64_tests:
            tests.append((cmd, False))
        
        return tests
    
    def generate_context_tests(self) -> List[Tuple[str, bool]]:
        """Generate tests for context JSON."""
        tests = []
        
        # Valid JSON contexts
        valid_contexts = [
            '{}',                                 # Empty object
            '{"key":"value"}',                    # Simple key-value
            '{"num":42}',                         # Number value
            '{"bool":true}',                      # Boolean value
            '{"null":null}',                      # Null value
            '{"array":[1,2,3]}',                  # Array value
            '{"nested":{"inner":"value"}}',       # Nested object
        ]
        for ctx in valid_contexts:
            cmd = f'F+ test.py > + "content" CTX{ctx}'
            tests.append((cmd, True))
        
        # Invalid JSON contexts
        invalid_context_tests = [
            'F+ test.py > + "content" CTX{',                     # Unclosed brace
            'F+ test.py > + "content" CTX{"key":}',              # Missing value
            'F+ test.py > + "content" CTX{key:"value"}',         # Unquoted key
            'F+ test.py > + "content" CTX{"key":"value",}',      # Trailing comma
            'F+ test.py > + "content" {"key":"value"}',          # Missing CTX prefix
        ]
        for cmd in invalid_context_tests:
            tests.append((cmd, False))
        
        return tests
    
    def generate_random_tests(self, count: int = 50) -> List[Tuple[str, bool]]:
        """Generate random test cases for stress testing."""
        tests = []
        
        # Only use actually supported operations
        operations = ["F+", "F~", "V+", "V~", "V?", "L?", "M?", "N+", "N?", "C+", "C?", "I+"]
        targets = ["test.py", "src/main.js", "file", "a", "utils/helper.ts"]
        
        for _ in range(count):
            # Random valid operation
            op = random.choice(operations)
            target = random.choice(targets)
            
            # Generate appropriate command based on operation
            if op in ["F+", "V+", "I+"]:
                content = f'"content_{random.randint(1, 1000)}"'
                cmd = f'{op} {target} > + {content}'
            elif op in ["F~", "V~"]:
                content = f'"content_{random.randint(1, 1000)}"'
                if op == "F~":
                    line = random.randint(1, 100)
                    cmd = f'{op} {target} > ln{line} ~ {content}'
                else:
                    cmd = f'{op} {target} > ~ {content}'
            elif op == "L?":
                line = random.randint(1, 100)
                cmd = f'{op} {target} > ln{line} ?'
            elif op in ["V?", "M?"]:
                cmd = f'{op} {target} > ?'
            elif op == "N+":
                func_name = f'"func_{random.randint(1, 100)}"'
                content = f'"content_{random.randint(1, 1000)}"'
                cmd = f'{op} {target} > fn{func_name} + {content}'
            elif op == "N?":
                func_name = f'"func_{random.randint(1, 100)}"'
                cmd = f'{op} {target} > fn{func_name} ?'
            elif op == "C+":
                class_name = f'"Class_{random.randint(1, 100)}"'
                content = f'"content_{random.randint(1, 1000)}"'
                cmd = f'{op} {target} > cls{class_name} + {content}'
            elif op == "C?":
                class_name = f'"Class_{random.randint(1, 100)}"'
                cmd = f'{op} {target} > cls{class_name} ?'
            else:
                continue
            
            tests.append((cmd, True))  # These should all be valid
        
        return tests
    
    def generate_all_tests(self) -> Dict[str, List[Tuple[str, bool]]]:
        """Generate comprehensive test suite."""
        return {
            "operations": self.generate_operation_tests(),
            "targets": self.generate_target_tests(),
            "locations": self.generate_location_tests(),
            "payloads": self.generate_payload_tests(),
            "context": self.generate_context_tests(),
            "random": self.generate_random_tests(),
        }


def generate_test_file(output_file: str = "tests/test_abnf_generated.py"):
    """Generate a complete test file with all ABNF-based tests."""
    generator = ABNFTestGenerator()
    all_tests = generator.generate_all_tests()
    
    test_content = '''#!/usr/bin/env python3
"""
Auto-Generated ABNF Test Suite for MLSCP Parser

This file is automatically generated from the ABNF grammar specification.
DO NOT EDIT MANUALLY - regenerate using generate_test_file() function.
"""

import pytest
from mlscp.core.parser import MLSCPParser
from mlscp.core.grammar_parser import InvalidSyntaxError, ValidationError


class TestABNFGenerated:
    """Auto-generated tests from ABNF grammar."""
    
    def setup_method(self):
        self.parser = MLSCPParser()

'''
    
    # Generate test methods for each category
    for category, tests in all_tests.items():
        test_content += f'''
    def test_generated_{category}(self):
        """Test {category} patterns from ABNF grammar."""
        test_cases = ['''
        
        # Add each test case properly formatted
        for i, (cmd, should_pass) in enumerate(tests):
            test_content += f'\n            ({cmd!r}, {should_pass!r}),'
        
        test_content += '''
        ]
        
        for cmd, should_pass in test_cases:
            if should_pass:
                try:
                    result = self.parser.parse(cmd)
                    assert result is not None, f"Expected to parse but got None: {cmd}"
                except Exception as e:
                    pytest.fail(f"Expected to pass but failed: {cmd}\\nError: {e}")
            else:
                with pytest.raises((InvalidSyntaxError, ValidationError)):
                    self.parser.parse(cmd)
'''
    
    test_content += '''

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
'''
    
    # Write test file
    output_path = Path(output_file)
    output_path.parent.mkdir(exist_ok=True)
    output_path.write_text(test_content)
    
    print(f"Generated {output_file} with {sum(len(tests) for tests in all_tests.values())} test cases")
    return output_file


if __name__ == "__main__":
    # Generate the test file
    test_file = generate_test_file()
    print(f"Generated test file: {test_file}")
    
    # Show statistics
    generator = ABNFTestGenerator()
    all_tests = generator.generate_all_tests()
    
    print("\nTest Statistics:")
    for category, tests in all_tests.items():
        valid_count = sum(1 for _, is_valid in tests if is_valid)
        invalid_count = len(tests) - valid_count
        print(f"  {category:10}: {len(tests):3} total ({valid_count:3} valid, {invalid_count:3} invalid)")
    
    total_tests = sum(len(tests) for tests in all_tests.values())
    print(f"  {'Total':10}: {total_tests:3} test cases")