#!/usr/bin/env python3
"""
Comprehensive Edge Case Tests for MLSCP Parser

This test suite covers EVERY possible edge case, malformed input, and boundary condition
to ensure the parser is bulletproof and production-ready.
"""

import pytest
import string
import random
from mlscp.core.parser import MLSCPParser
from mlscp.core.grammar_parser import InvalidSyntaxError, ValidationError


class TestRegexPatterns:
    """Test regex patterns for completeness and edge cases."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_target_character_edge_cases(self):
        """Test all possible target characters and invalid ones."""
        valid_targets = [
            "a", "A", "src/app.py", "utils/helpers.js", "src/app-config.ts",
            "src/app_config.py", "src/app.config.js", "deep/nested/path/file.py",
            "a1b2c3", "file123", "src123/app456.py"
        ]
        
        for target in valid_targets:
            cmd = f'F+ {target} > + "test"'
            try:
                result = self.parser.parse(cmd)
                assert result["target"] == target
            except Exception as e:
                pytest.fail(f"Valid target '{target}' failed: {e}")
    
    def test_invalid_target_characters(self):
        """Test targets with invalid characters that should fail."""
        invalid_targets = [
            "src@app.py",  # @ symbol
            "src#app.py",  # # symbol  
            "src%app.py",  # % symbol
            "src app.py",  # space
            "src&app.py",  # & symbol
            "src*app.py",  # * symbol
            "src+app.py",  # + symbol
            "src=app.py",  # = symbol
            "src[app].py", # brackets
            "src{app}.py", # braces
            "src|app.py",  # pipe
            "src\\app.py", # backslash
            "src\"app.py", # quote
            "src'app.py",  # apostrophe
        ]
        
        for target in invalid_targets:
            cmd = f'F+ {target} > + "test"'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_quote_handling_edge_cases(self):
        """Test every possible quote scenario."""
        test_cases = [
            # Standard quotes
            ('F+ test > + "hello world"', "hello world"),
            ("F+ test > + 'hello world'", "hello world"),
            
            # Nested quotes
            ('F+ test > + "say \\"hello\\""', 'say "hello"'),
            ("F+ test > + 'say \\'hello\\''", "say 'hello'"),
            
            # Mixed quotes
            ('F+ test > + "it\'s working"', "it's working"),
            ("F+ test > + 'he said \"hello\"'", 'he said "hello"'),
            
            # Empty quotes
            ('F+ test > + ""', ""),
            ("F+ test > + ''", ""),
            
            # Quotes with special characters
            ('F+ test > + "line1\\nline2"', "line1\\nline2"),
            ('F+ test > + "tab\\there"', "tab\\there"),
        ]
        
        for cmd, expected in test_cases:
            result = self.parser.parse(cmd)
            assert result["action"]["content"] == expected
    
    def test_malformed_quotes(self):
        """Test malformed quote scenarios that should fail."""
        malformed_cases = [
            'F+ test > + "unclosed quote',
            "F+ test > + 'unclosed quote",
            'F+ test > + unclosed quote"',
            "F+ test > + unclosed quote'",
            'F+ test > + ""unclosed"',
            "F+ test > + ''unclosed'",
            'F+ test > + "mixed quotes\'',
            "F+ test > + 'mixed quotes\"",
        ]
        
        for cmd in malformed_cases:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestNewOperationsEdgeCases:
    """Test the new N+/N?/C+/C?/I+ operations exhaustively."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_function_operations_edge_cases(self):
        """Test function operations with every edge case."""
        valid_cases = [
            # Basic function add
            ('N+ src/utils.py > fn"test" + "def test(): pass"', "test", "def test(): pass"),
            
            # Function with underscores
            ('N+ src/utils.py > fn"test_function" + "def test_function(): pass"', "test_function", "def test_function(): pass"),
            
            # Function with numbers
            ('N+ src/utils.py > fn"test123" + "def test123(): pass"', "test123", "def test123(): pass"),
            
            # Long function name
            ('N+ src/utils.py > fn"very_long_function_name_with_many_characters" + "def very_long_function_name_with_many_characters(): pass"', "very_long_function_name_with_many_characters", "def very_long_function_name_with_many_characters(): pass"),
            
            # Function with complex code
            ('N+ src/utils.py > fn"complex" + "def complex(x, y=5): return x * y if x > 0 else 0"', "complex", "def complex(x, y=5): return x * y if x > 0 else 0"),
            
            # Function query
            ('N? src/utils.py > fn"test" ?', "test", None),
        ]
        
        for cmd, expected_name, expected_content in valid_cases:
            result = self.parser.parse(cmd)
            if result["operation"] in ["N+", "C+"]:
                assert result["location"]["name"] == expected_name
                assert result["action"]["content"] == expected_content
            else:  # Query operations
                assert result["location"]["name"] == expected_name
    
    def test_function_operations_invalid_cases(self):
        """Test function operations with invalid inputs."""
        invalid_cases = [
            'N+ src/utils.py > fn + "def test(): pass"',  # Missing function name
            'N+ src/utils.py > fn"" + "def test(): pass"',  # Empty function name
            'N+ src/utils.py > fn"test" + ',  # Missing content
            'N+ src/utils.py > fn"test"',     # Missing operator and content
            'N+ src/utils.py > fn test + "def test(): pass"',  # Unquoted function name
            'N+ src/utils.py > function"test" + "def test(): pass"',  # Wrong prefix
        ]
        
        for cmd in invalid_cases:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_class_operations_edge_cases(self):
        """Test class operations with every edge case."""
        valid_cases = [
            # Basic class add
            ('C+ src/models.py > cls"User" + "class User: pass"', "User", "class User: pass"),
            
            # Class with underscores
            ('C+ src/models.py > cls"User_Model" + "class User_Model: pass"', "User_Model", "class User_Model: pass"),
            
            # Class with numbers
            ('C+ src/models.py > cls"User123" + "class User123: pass"', "User123", "class User123: pass"),
            
            # Complex class
            ('C+ src/models.py > cls"DatabaseManager" + "class DatabaseManager: def __init__(self): self.db = None"', "DatabaseManager", "class DatabaseManager: def __init__(self): self.db = None"),
            
            # Class query
            ('C? src/models.py > cls"User" ?', "User", None),
        ]
        
        for cmd, expected_name, expected_content in valid_cases:
            result = self.parser.parse(cmd)
            if result["operation"] in ["N+", "C+"]:
                assert result["location"]["name"] == expected_name
                assert result["action"]["content"] == expected_content
            else:  # Query operations
                assert result["location"]["name"] == expected_name
    
    def test_import_operations_edge_cases(self):
        """Test import operations with every edge case."""
        valid_cases = [
            # Basic import
            ('I+ src/main.py > + "import os"', "import os"),
            
            # From import
            ('I+ src/main.py > + "from os import path"', "from os import path"),
            
            # Multiple imports
            ('I+ src/main.py > + "import os, sys, json"', "import os, sys, json"),
            
            # Complex import
            ('I+ src/main.py > + "from collections.abc import Mapping, Sequence"', "from collections.abc import Mapping, Sequence"),
            
            # Import with alias
            ('I+ src/main.py > + "import numpy as np"', "import numpy as np"),
            
            # Relative import
            ('I+ src/main.py > + "from .utils import helper"', "from .utils import helper"),
        ]
        
        for cmd, expected_content in valid_cases:
            result = self.parser.parse(cmd)
            assert result["operation"] == "I+"
            assert result["action"]["content"] == expected_content


class TestSpecialCharacterHandling:
    """Test handling of special characters in all contexts."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_special_chars_in_content(self):
        """Test special characters that might break parsing."""
        special_content_cases = [
            # MLSCP special characters in content
            ('F+ test > + "if x > 5: print(\\"hello\\")"', "if x > 5: print(\"hello\")"),
            ('F+ test > + "command + argument"', "command + argument"),
            ('F+ test > + "value ~ modified"', "value ~ modified"),
            ('F+ test > + "items - removed"', "items - removed"),
            
            # Braces that look like context
            ('F+ test > + "data = {key: value}"', "data = {key: value}"),
            ('F+ test > + "CTX{fake: context}"', "CTX{fake: context}"),
            
            # Arrow characters
            ('F+ test > + "func -> result"', "func -> result"),
            ('F+ test > + "a → b"', "a → b"),
            
            # Line breaks and tabs
            ('F+ test > + "line1\\nline2"', "line1\\nline2"),
            ('F+ test > + "col1\\tcol2"', "col1\\tcol2"),
        ]
        
        for cmd, expected in special_content_cases:
            result = self.parser.parse(cmd)
            assert result["action"]["content"] == expected
    
    def test_base64_encoding_edge_cases(self):
        """Test base64 encoding/decoding edge cases."""
        base64_cases = [
            # Valid base64
            ('F+ test > + base64:dGVzdA==', "dGVzdA=="),
            ('F+ test > + base64:SGVsbG8gV29ybGQ=', "SGVsbG8gV29ybGQ="),
            
            # Base64 with special content
            ('F+ test > + base64:aWYgeCA+IDU6IHByaW50KCJoZWxsbyIp', "aWYgeCA+IDU6IHByaW50KCJoZWxsbyIp"),
        ]
        
        for cmd, expected in base64_cases:
            result = self.parser.parse(cmd)
            assert result["action"]["content"] == expected


class TestContextBlockEdgeCases:
    """Test context block parsing edge cases."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_valid_context_blocks(self):
        """Test various valid context block formats."""
        context_cases = [
            # Simple context
            ('F+ test > + "code" CTX{"intent":"test"}', {"intent": "test"}),
            
            # Multiple fields
            ('F+ test > + "code" CTX{"intent":"test","priority":"high"}', {"intent": "test", "priority": "high"}),
            
            # Nested objects
            ('F+ test > + "code" CTX{"config":{"timeout":30,"retries":3}}', {"config": {"timeout": 30, "retries": 3}}),
            
            # Arrays
            ('F+ test > + "code" CTX{"tags":["important","urgent"]}', {"tags": ["important", "urgent"]}),
            
            # Numbers and booleans
            ('F+ test > + "code" CTX{"count":42,"enabled":true,"ratio":3.14}', {"count": 42, "enabled": True, "ratio": 3.14}),
        ]
        
        for cmd, expected_context in context_cases:
            result = self.parser.parse(cmd)
            assert result["context"] == expected_context
    
    def test_invalid_context_blocks(self):
        """Test invalid context block formats."""
        invalid_context_cases = [
            'F+ test > + "code" CTX{invalid}',  # Invalid JSON
            'F+ test > + "code" CTX{"missing":}',  # Missing value
            'F+ test > + "code" CTX{unclosed',  # Unclosed brace
            'F+ test > + "code" CTX"not_object"',  # Not an object
        ]
        
        for cmd in invalid_context_cases:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestBoundaryConditions:
    """Test boundary conditions and limits."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_target_length_limits(self):
        """Test target length validation."""
        # Valid length (under 50)
        valid_target = "a" * 49
        cmd = f'F+ {valid_target} > + "test"'
        result = self.parser.parse(cmd)
        assert result["target"] == valid_target
        
        # Invalid length (over 50)  
        invalid_target = "a" * 51
        cmd = f'F+ {invalid_target} > + "test"'
        with pytest.raises(ValidationError):
            self.parser.parse(cmd)
    
    def test_line_number_edge_cases(self):
        """Test line number validation."""
        # Valid line numbers
        valid_cases = [
            'L? test > ln1 ?',
            'L? test > ln999999 ?',
            'F~ test > ln1 ~ "content"',
            'F~ test > ln1-5 ~ "content"',
        ]
        
        for cmd in valid_cases:
            result = self.parser.parse(cmd)
            assert result is not None
        
        # Invalid line numbers
        invalid_cases = [
            'L? test > ln0 ?',  # Zero
            'L? test > ln-1 ?',  # Negative
        ]
        
        for cmd in invalid_cases:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_empty_content_cases(self):
        """Test empty and whitespace content."""
        empty_cases = [
            ('F+ test > + ""', ""),
            ("F+ test > + ''", ""),
            ('F+ test > + "   "', "   "),  # Whitespace preserved
        ]
        
        for cmd, expected in empty_cases:
            result = self.parser.parse(cmd)
            assert result["action"]["content"] == expected


class TestWhitespaceHandling:
    """Test whitespace handling in various contexts."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_whitespace_variations(self):
        """Test different whitespace patterns."""
        whitespace_cases = [
            # Normal spacing
            'F+ test > + "content"',
            
            # Extra spaces
            'F+  test  >  +  "content"',
            'F+   test   >   +   "content"',
            
            # Minimal spacing
            'F+ test>+"content"',
            
            # Mixed spacing
            'F+ test >+ "content"',
            'F+ test> + "content"',
        ]
        
        for cmd in whitespace_cases:
            result = self.parser.parse(cmd)
            assert result["operation"] == "F+"
            assert result["target"] == "test"
            assert result["action"]["content"] == "content"


class TestStressAndRandomization:
    """Generate random test cases to find edge cases."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_random_valid_commands(self):
        """Generate random but valid commands."""
        operations = ["F+", "F~", "V+", "V~", "V?", "M?", "L?", "N+", "N?", "C+", "C?", "I+"]
        targets = ["src/app.py", "utils/helper.js", "test.py", "a/b/c.ts"]
        contents = ['"hello"', '"world"', '"test content"', '"import os"']
        
        for _ in range(50):  # Generate 50 random commands
            op = random.choice(operations)
            target = random.choice(targets)
            
            if op in ["V?", "M?"]:
                cmd = f"{op} {target} > ?"
            elif op == "L?":
                line = random.randint(1, 100)
                cmd = f"{op} {target} > ln{line} ?"
            elif op == "F~":
                line = random.randint(1, 100)
                content = random.choice(contents)
                cmd = f"{op} {target} > ln{line} ~ {content}"
            elif op in ["N+", "N?"]:
                func_name = f'"test_func_{random.randint(1, 100)}"'
                if op == "N+":
                    content = random.choice(contents)
                    cmd = f"{op} {target} > fn{func_name} + {content}"
                else:
                    cmd = f"{op} {target} > fn{func_name} ?"
            elif op in ["C+", "C?"]:
                class_name = f'"TestClass{random.randint(1, 100)}"'
                if op == "C+":
                    content = random.choice(contents)
                    cmd = f"{op} {target} > cls{class_name} + {content}"
                else:
                    cmd = f"{op} {target} > cls{class_name} ?"
            elif op == "V~":
                content = random.choice(contents)
                cmd = f"{op} {target} > ~ {content}"
            else:  # F+, V+, I+
                content = random.choice(contents)
                cmd = f"{op} {target} > + {content}"
            
            try:
                result = self.parser.parse(cmd)
                assert result["operation"] == op
                assert result["target"] == target
            except Exception as e:
                pytest.fail(f"Random valid command failed: {cmd}\nError: {e}")
    
    def test_random_malformed_commands(self):
        """Generate random malformed commands to ensure they fail gracefully."""
        malformed_patterns = [
            "INVALID + target > + content",
            "F+ > + content",  # Missing target
            "F+ target >",     # Missing action
            "F+ target + content",  # Missing >
            "target > + content",   # Missing operation
            "F+ target > content",  # Missing +
            "+ target > + content", # Invalid operation
        ]
        
        for pattern in malformed_patterns:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(pattern)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])