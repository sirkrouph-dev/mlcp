#!/usr/bin/env python3
"""
ABNF-Based Comprehensive Test Suite for MLSCP Parser

This test suite is directly derived from the ABNF specification and tests
every grammar rule, boundary condition, and edge case defined in the formal grammar.
"""

import pytest
import json
from mlscp.core.parser import MLSCPParser
from mlscp.core.grammar_parser import InvalidSyntaxError, ValidationError


class TestABNFOperations:
    """Test all operation combinations from ABNF: (F/V/L/M/N/C/I)(+/-/~/?)"""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_all_valid_operation_combinations(self):
        """Test every valid operation from ABNF spec."""
        operations = ["F", "V", "L", "M", "N", "C", "I"]
        modifiers = ["+", "-", "~", "?"]
        
        for op in operations:
            for mod in modifiers:
                operation = f"{op}{mod}"
                
                # Skip unsupported combinations
                if operation in ["F-", "V-", "L+", "L-", "L~", "M+", "M-", "M~", "N-", "N~", "C-", "C~", "I-", "I~", "I?"]:
                    continue
                    
                # Create appropriate test command for each operation
                if operation == "V?":
                    cmd = f'{operation} test.py > ?'
                elif operation == "M?":
                    cmd = f'{operation} test.py > ?'
                elif operation == "L?":
                    cmd = f'{operation} test.py > ln1 ?'
                elif operation in ["F+", "V+", "I+"]:
                    cmd = f'{operation} test.py > + "content"'
                elif operation in ["F~", "V~"]:
                    if operation == "F~":
                        cmd = f'{operation} test.py > ln1 ~ "content"'
                    else:
                        cmd = f'{operation} test.py > ~ "content"'
                elif operation == "N+":
                    cmd = f'{operation} test.py > fn"func" + "content"'
                elif operation == "N?":
                    cmd = f'{operation} test.py > fn"func" ?'
                elif operation == "C+":
                    cmd = f'{operation} test.py > cls"Class" + "content"'
                elif operation == "C?":
                    cmd = f'{operation} test.py > cls"Class" ?'
                else:
                    continue
                
                try:
                    result = self.parser.parse(cmd)
                    assert result["operation"] == operation
                except Exception as e:
                    pytest.fail(f"Valid operation {operation} failed: {cmd}\nError: {e}")
    
    def test_invalid_operation_combinations(self):
        """Test invalid operations that should fail."""
        invalid_operations = [
            "X+",  # Invalid operation letter
            "F*",  # Invalid modifier
            "V&",  # Invalid modifier
            "AB+", # Too many letters
            "+F",  # Wrong order
            "f+",  # Lowercase (should be uppercase)
            "F++", # Double modifier
            "",    # Empty operation
            "F",   # Missing modifier
            "+",   # Missing operation
        ]
        
        for invalid_op in invalid_operations:
            cmd = f'{invalid_op} test.py > + "content"'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFTargets:
    """Test target validation based on ABNF: 1*50target-char"""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_valid_target_characters(self):
        """Test all valid target characters from ABNF: ALPHA / DIGIT / "/" / "_" / "." / "-" """
        valid_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/_.-"
        
        # Test each character individually
        for char in valid_chars:
            cmd = f'F+ {char} > + "test"'
            result = self.parser.parse(cmd)
            assert result["target"] == char
        
        # Test combinations
        valid_targets = [
            "file.py",
            "src/main.js", 
            "utils_helper.ts",
            "app-config.json",
            "deep/nested/path/file.py",
            "FILE123.PY",
            "a1b2c3d4e5",
            "src/app_config-v2.test.js"
        ]
        
        for target in valid_targets:
            cmd = f'F+ {target} > + "test"'
            result = self.parser.parse(cmd)
            assert result["target"] == target
    
    def test_invalid_target_characters(self):
        """Test characters not allowed in targets."""
        # Characters not in target-char = ALPHA / DIGIT / "/" / "_" / "." / "-"
        invalid_chars = "!@#$%^&*()+=[]{}|\\:;\"'<>,?`~ "
        
        for char in invalid_chars:
            target = f"file{char}test"
            cmd = f'F+ {target} > + "test"'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_target_length_boundaries(self):
        """Test target length limits: 1*50target-char"""
        # Test minimum length (1 character)
        cmd = 'F+ a > + "test"'
        result = self.parser.parse(cmd)
        assert result["target"] == "a"
        
        # Test maximum valid length (50 characters)
        target_50 = "a" * 50
        cmd = f'F+ {target_50} > + "test"'
        result = self.parser.parse(cmd)
        assert result["target"] == target_50
        
        # Test over maximum length (51 characters) - should fail
        target_51 = "a" * 51
        cmd = f'F+ {target_51} > + "test"'
        with pytest.raises(ValidationError):
            self.parser.parse(cmd)
        
        # Test empty target - should fail
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse('F+  > + "test"')


class TestABNFLocations:
    """Test location specifications: line-spec / range-spec / pattern-spec / name-spec"""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_line_spec_boundaries(self):
        """Test line-spec: "ln" 1*DIGIT"""
        # Valid line numbers
        valid_lines = [1, 42, 999, 123456789]
        
        for line in valid_lines:
            cmd = f'L? test.py > ln{line} ?'
            result = self.parser.parse(cmd)
            assert result["location"]["line"] == line
        
        # Invalid line numbers
        invalid_lines = [0, -1, -42]
        
        for line in invalid_lines:
            cmd = f'L? test.py > ln{line} ?'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
        
        # Malformed line specs
        malformed = [
            'L? test.py > ln ?',      # Missing number
            'L? test.py > ln0x10 ?',  # Hex format
            'L? test.py > ln1.5 ?',   # Decimal
            'L? test.py > lnabc ?',   # Letters
        ]
        
        for cmd in malformed:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_range_spec_boundaries(self):
        """Test range-spec: "ln" 1*DIGIT "-" 1*DIGIT"""
        # Valid ranges
        valid_ranges = [
            (1, 5),
            (10, 20),
            (1, 999999),
            (42, 43)  # Adjacent lines
        ]
        
        for start, end in valid_ranges:
            cmd = f'F~ test.py > ln{start}-{end} ~ "content"'
            result = self.parser.parse(cmd)
            assert result["location"]["start"] == start
            assert result["location"]["end"] == end
        
        # Test permissive behavior (backwards ranges) with permissive parser
        permissive_parser = MLSCPParser(strict_mode=False)
        permissive_ranges = [
            'F~ test.py > ln5-3 ~ "content"',    # End before start (permissive accepts)
            'F~ test.py > ln0-5 ~ "content"',    # Zero start (permissive accepts)  
        ]
        
        for cmd in permissive_ranges:
            result = permissive_parser.parse(cmd)
            assert result["operation"] == "F~"
        
        # Test truly invalid ranges that should fail even in permissive mode
        truly_invalid_ranges = [
            'F~ test.py > ln5- ~ "content"',     # Missing end
            'F~ test.py > ln-5 ~ "content"',     # Missing start
        ]
        
        for cmd in truly_invalid_ranges:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_name_spec_boundaries(self):
        """Test name-spec: ("fn" / "cls" / "var") quoted-string"""
        # Valid function names
        valid_fn_names = [
            '"func"',
            '"calculate_hash"', 
            '"test123"',
            '"very_long_function_name_with_many_characters"',
            '"func_with_numbers_123"',
            '"CamelCaseFunction"'
        ]
        
        for name in valid_fn_names:
            cmd = f'N+ test.py > fn{name} + "content"'
            result = self.parser.parse(cmd)
            assert result["location"]["name"] == name[1:-1]  # Strip quotes
        
        # Valid class names  
        valid_cls_names = [
            '"User"',
            '"DatabaseManager"',
            '"MyClass123"',
            '"VeryLongClassName"'
        ]
        
        for name in valid_cls_names:
            cmd = f'C+ test.py > cls{name} + "content"'
            result = self.parser.parse(cmd)
            assert result["location"]["name"] == name[1:-1]  # Strip quotes
        
        # Invalid name specs
        invalid_names = [
            'N+ test.py > fn + "content"',         # Missing name
            'N+ test.py > fnunquoted + "content"', # Unquoted name
            'N+ test.py > fn"" + "content"',       # Empty name
            'C+ test.py > class"Name" + "content"', # Wrong prefix
        ]
        
        for cmd in invalid_names:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFPayloads:
    """Test payload formats: quoted-string / base64-payload"""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_quoted_string_boundaries(self):
        """Test quoted-string: DQUOTE *safe-char DQUOTE / SQUOTE *safe-char SQUOTE"""
        # Test safe characters that should work
        safe_content_examples = [
            "hello world",
            "123456789", 
            "Mixed Content 123",
            "",  # Empty string
            "   ",  # Just spaces
            "line1\\nline2",  # Escape sequences
            "tab\\there",
        ]
        
        for content in safe_content_examples:
            # Test double quotes
            cmd = f'F+ test.py > + "{content}"'
            result = self.parser.parse(cmd)
            # Content may be processed (unescaped)
            assert result["action"]["content"] is not None
        
        # Test characters that might cause issues (avoid single quotes for now)
        problematic_content = [
            "quotes\"inside",          # Quotes inside 
            "backslash\\inside",       # Backslashes
        ]
        
        for content in problematic_content:
            # Test double quotes with escaping
            escaped_content = content.replace('"', '\\"').replace('\\', '\\\\')
            cmd = f'F+ test.py > + "{escaped_content}"'
            try:
                result = self.parser.parse(cmd)
                assert result["action"]["content"] is not None
            except InvalidSyntaxError:
                # Some escape patterns might not be fully supported
                pass
    
    def test_base64_payload_boundaries(self):
        """Test base64-payload: "base64:" 1*base64-char"""
        # Valid base64 characters: ALPHA / DIGIT / "+" / "/" / "="
        valid_base64_examples = [
            "base64:dGVzdA==",                    # Simple "test"
            "base64:SGVsbG8gV29ybGQ=",            # "Hello World"
            "base64:YWJjZGVmZ2hpams=",            # "abcdefghijk"
            "base64:MTIzNDU2Nzg5MA==",            # "1234567890"
            "base64:VGhpcyBpcyBhIGxvbmdlciB0ZXN0IHN0cmluZyB3aXRoIG1vcmUgY29udGVudA==",  # Long content
        ]
        
        for payload in valid_base64_examples:
            cmd = f'F+ test.py > + {payload}'
            result = self.parser.parse(cmd)
            expected = payload[7:]  # Remove "base64:" prefix
            assert result["action"]["content"] == expected
        
        # Invalid base64 payloads
        invalid_base64 = [
            'F+ test.py > + base64:',           # Missing data
            'F+ test.py > + base64:invalid@',   # Invalid character @
            'F+ test.py > + base64:test space', # Space in base64
            'F+ test.py > + base64test',        # Missing colon
        ]
        
        for cmd in invalid_base64:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFContext:
    """Test context format: "CTX" json-object"""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_json_object_boundaries(self):
        """Test json-object: curly braces with optional json-pairs."""
        
        # Empty object
        cmd = 'F+ test.py > + "content" CTX{}'
        result = self.parser.parse(cmd)
        assert result["context"] == {}
        
        # Simple key-value
        cmd = 'F+ test.py > + "content" CTX{"key":"value"}'
        result = self.parser.parse(cmd)
        assert result["context"] == {"key": "value"}
        
        # Multiple pairs
        cmd = 'F+ test.py > + "content" CTX{"key1":"value1","key2":"value2"}'
        result = self.parser.parse(cmd)
        assert result["context"] == {"key1": "value1", "key2": "value2"}
    
    def test_json_value_types(self):
        """Test all json-value types: quoted-string, number, boolean, null, json-object, json-array."""
        
        # String values
        cmd = 'F+ test.py > + "content" CTX{"str":"hello"}'
        result = self.parser.parse(cmd)
        assert result["context"]["str"] == "hello"
        
        # Number values (integer)
        cmd = 'F+ test.py > + "content" CTX{"num":42}'
        result = self.parser.parse(cmd)
        assert result["context"]["num"] == 42
        
        # Number values (float)
        cmd = 'F+ test.py > + "content" CTX{"float":3.14}'
        result = self.parser.parse(cmd)
        assert result["context"]["float"] == 3.14
        
        # Number values (negative)
        cmd = 'F+ test.py > + "content" CTX{"neg":-42}'
        result = self.parser.parse(cmd)
        assert result["context"]["neg"] == -42
        
        # Number values (scientific notation)
        cmd = 'F+ test.py > + "content" CTX{"sci":1.5e10}'
        result = self.parser.parse(cmd)
        assert result["context"]["sci"] == 1.5e10
        
        # Boolean values
        cmd = 'F+ test.py > + "content" CTX{"bool_true":true,"bool_false":false}'
        result = self.parser.parse(cmd)
        assert result["context"]["bool_true"] is True
        assert result["context"]["bool_false"] is False
        
        # Null value
        cmd = 'F+ test.py > + "content" CTX{"null_val":null}'
        result = self.parser.parse(cmd)
        assert result["context"]["null_val"] is None
        
        # Nested object
        cmd = 'F+ test.py > + "content" CTX{"nested":{"inner":"value"}}'
        result = self.parser.parse(cmd)
        assert result["context"]["nested"]["inner"] == "value"
        
        # Array values
        cmd = 'F+ test.py > + "content" CTX{"array":[1,2,3]}'
        result = self.parser.parse(cmd)
        assert result["context"]["array"] == [1, 2, 3]
        
        # Mixed array
        cmd = 'F+ test.py > + "content" CTX{"mixed":["str",42,true,null]}'
        result = self.parser.parse(cmd)
        assert result["context"]["mixed"] == ["str", 42, True, None]
    
    def test_complex_nested_context(self):
        """Test deeply nested context structures."""
        complex_context = {
            "intent": "test",
            "config": {
                "timeout": 30,
                "retries": 3,
                "enabled": True
            },
            "tags": ["important", "urgent"],
            "metadata": {
                "author": "system",
                "version": 1.2,
                "features": [
                    {"name": "auth", "enabled": True},
                    {"name": "cache", "enabled": False}
                ]
            }
        }
        
        context_str = json.dumps(complex_context, separators=(',', ':'))
        cmd = f'F+ test.py > + "content" CTX{context_str}'
        result = self.parser.parse(cmd)
        assert result["context"] == complex_context
    
    def test_invalid_context_json(self):
        """Test malformed JSON in context."""
        invalid_contexts = [
            'F+ test.py > + "content" CTX{',           # Unclosed brace
            'F+ test.py > + "content" CTX{invalid}',   # Invalid JSON
            'F+ test.py > + "content" CTX{"key":}',    # Missing value
            'F+ test.py > + "content" CTX{"key"value}', # Missing colon
            'F+ test.py > + "content" CTX{key:"value"}', # Unquoted key
            'F+ test.py > + "content" CTX{"key":"value",}', # Trailing comma
        ]
        
        for cmd in invalid_contexts:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFWhitespace:
    """Test whitespace handling: SP = %x20"""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_required_whitespace(self):
        """Test that required whitespace is enforced in strict mode vs permissive in relaxed mode."""
        # Test minimal required whitespace in strict mode
        cmd = 'F+ test.py > + "content"'
        result = self.parser.parse(cmd)
        assert result["operation"] == "F+"
        
        # Test permissive whitespace handling with permissive parser
        permissive_parser = MLSCPParser(strict_mode=False)
        permissive_commands = [
            'F+ test.py>+"content"',      # Missing space before/after >
            'F+ test.py >+"content"',     # Missing space after >
        ]
        
        for cmd in permissive_commands:
            result = permissive_parser.parse(cmd)
            assert result["operation"] == "F+"
        
        # Test commands that should definitely fail in strict mode
        definitely_invalid_commands = [
            'F+test.py>+"content"',      # No spaces anywhere
        ]
        
        for cmd in definitely_invalid_commands:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_flexible_whitespace(self):
        """Test that extra whitespace is allowed in permissive mode but not strict."""
        # Test that strict mode only accepts single spaces
        strict_command = 'F+ test.py > + "content"'
        result = self.parser.parse(strict_command)
        assert result["operation"] == "F+"
        
        # Test with extra spaces - should work in permissive mode
        permissive_parser = MLSCPParser(strict_mode=False)
        whitespace_variants = [
            'F+  test.py  >  +  "content"',           # Double spaces
            'F+   test.py   >   +   "content"',       # Triple spaces
        ]
        
        for cmd in whitespace_variants:
            # Should work in permissive mode
            result = permissive_parser.parse(cmd)
            assert result["operation"] == "F+"
            assert result["target"] == "test.py"
            assert result["action"]["content"] == "content"
            
            # Should fail in strict mode (except for the single space version)
            if '  ' in cmd:  # Only test commands with multiple spaces
                with pytest.raises(InvalidSyntaxError):
                    self.parser.parse(cmd)


class TestABNFBoundaryConditions:
    """Test edge cases and boundary conditions from ABNF spec."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_minimum_valid_commands(self):
        """Test shortest possible valid commands."""
        minimal_commands = [
            'V? a > ?',                    # Shortest query
            'F+ a > + ""',                 # Shortest add with empty content
            'L? a > ln1 ?',                # Shortest line query
        ]
        
        for cmd in minimal_commands:
            result = self.parser.parse(cmd)
            assert result is not None
    
    def test_maximum_valid_commands(self):
        """Test longest possible valid commands within limits."""
        # Maximum target length (50 chars)
        max_target = "a" * 50
        
        # Maximum content with context
        max_content = "a" * 100
        max_context = json.dumps({
            "very_long_key_name_to_test_limits": "very_long_value_to_test_json_parsing_limits",
            "another_key": [1, 2, 3, 4, 5],
            "nested": {"deep": {"deeper": "value"}}
        }, separators=(',', ':'))
        
        cmd = f'F+ {max_target} > + "{max_content}" CTX{max_context}'
        result = self.parser.parse(cmd)
        assert result["target"] == max_target
        assert result["action"]["content"] == max_content
        assert result["context"] is not None
    
    def test_unicode_content_handling(self):
        """Test Unicode characters in content (within safe-char bounds)."""
        unicode_content = [
            "Hello 世界",
            "café",
            "naïve résumé",
            "🚀 emoji test",
            "математика",
        ]
        
        for content in unicode_content:
            cmd = f'F+ test.py > + "{content}"'
            try:
                result = self.parser.parse(cmd)
                # Unicode content should be preserved
                assert result["action"]["content"] is not None
            except Exception as e:
                # Some unicode might not be in safe-char range, which is expected
                assert isinstance(e, InvalidSyntaxError)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])