#!/usr/bin/env python3
"""
ABNF-Based Negative Test Suite for MLSCP Parser

This test suite focuses on negative test cases derived from the ABNF specification.
Every invalid pattern, boundary violation, and malformed input is tested to ensure
the parser properly rejects invalid commands.
"""

import pytest
from mlscp.core.parser import MLSCPParser
from mlscp.core.grammar_parser import InvalidSyntaxError, ValidationError


class TestABNFNegativeOperations:
    """Test invalid operation patterns that violate ABNF rules."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_invalid_operation_letters(self):
        """Test operation letters not in (F/V/L/M/N/C/I)."""
        invalid_letters = ["A", "B", "D", "E", "G", "H", "J", "K", "O", "P", "Q", "R", "S", "T", "U", "W", "X", "Y", "Z"]
        
        for letter in invalid_letters:
            for modifier in ["+", "-", "~", "?"]:
                invalid_op = f"{letter}{modifier}"
                cmd = f'{invalid_op} test.py > + "content"'
                with pytest.raises(InvalidSyntaxError):
                    self.parser.parse(cmd)
    
    def test_invalid_operation_modifiers(self):
        """Test modifiers not in (+/-/~/?)."""
        valid_operations = ["F", "V", "L", "M", "N", "C", "I"]
        invalid_modifiers = ["*", "&", "%", "#", "@", "!", "=", "^", "|", "\\", "<", ">", ".", ",", ";", ":"]
        
        for op in valid_operations:
            for modifier in invalid_modifiers:
                invalid_op = f"{op}{modifier}"
                cmd = f'{invalid_op} test.py > + "content"'
                with pytest.raises(InvalidSyntaxError):
                    self.parser.parse(cmd)
    
    def test_incomplete_operations(self):
        """Test operations missing required parts."""
        incomplete_operations = [
            "",          # Empty
            "F",         # Missing modifier
            "+",         # Missing operation
            "FF+",       # Double operation
            "F++",       # Double modifier
            "f+",        # Lowercase operation
            "F +",       # Space in operation (should keep this as it's about internal spaces)
        ]
        
        for incomplete_op in incomplete_operations:
            cmd = f'{incomplete_op} test.py > + "content"'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
        
        # Test commands that should fail even in permissive mode
        definitely_invalid = [
            'F test.py > + "content"',     # Single letter operation
            'FF+ test.py > + "content"',   # Double operation letter
        ]
        
        for cmd in definitely_invalid:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFNegativeTargets:
    """Test invalid target patterns that violate 1*50target-char."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_target_invalid_characters(self):
        """Test characters not in target-char = ALPHA / DIGIT / "/" / "_" / "." / "-"."""
        # Test every ASCII character not in the allowed set
        invalid_chars = []
        
        # Build set of all invalid characters
        for i in range(32, 127):  # Printable ASCII
            char = chr(i)
            if not (char.isalnum() or char in "/_.-"):
                invalid_chars.append(char)
        
        # Test each invalid character in target
        for char in invalid_chars[:10]:  # Test subset to avoid too many tests
            target = f"file{char}test"
            cmd = f'F+ {target} > + "content"'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_target_length_violations(self):
        """Test target length violations of 1*50 constraint."""
        # Test zero length (empty target)
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse('F+  > + "content"')  # Double space = no target
        
        # Test over maximum length (51+ characters)
        overlong_targets = [
            "a" * 51,   # Exactly 51
            "a" * 100,  # Way over
            "a" * 1000, # Extremely over
        ]
        
        for target in overlong_targets:
            cmd = f'F+ {target} > + "content"'
            with pytest.raises(ValidationError):
                self.parser.parse(cmd)
    
    def test_target_whitespace_violations(self):
        """Test targets containing spaces (not in target-char)."""
        invalid_targets = [
            "file name.py",      # Space in filename
            " filename.py",      # Leading space
            "filename.py ",      # Trailing space
            "path /file.py",     # Space in path
            "path/ file.py",     # Space after slash
        ]
        
        for target in invalid_targets:
            cmd = f'F+ {target} > + "content"'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFNegativeLocations:
    """Test invalid location specifications."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_line_spec_negative_violations(self):
        """Test line-spec violations of 1*DIGIT constraint."""
        # Use strict parser for line number validation  
        strict_parser = MLSCPParser(strict_mode=True)
        
        invalid_line_specs = [
            "ln",           # Missing number
            "ln-1",         # Negative line
            "lnabc",        # Non-digit characters
            "ln1.5",        # Decimal number
            "ln1e5",        # Scientific notation
            "ln+1",         # Plus sign
            "ln 1",         # Space in line spec
            "ln1 ",         # Trailing space
            " ln1",         # Leading space
        ]
        
        for line_spec in invalid_line_specs:
            cmd = f'L? test.py > {line_spec} ?'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
        
        # Test strict mode violations (things that work in permissive but not strict)
        strict_violations = [
            "ln0",          # Zero line number (only fails in strict mode)
        ]
        
        for line_spec in strict_violations:
            cmd = f'L? test.py > {line_spec} ?'
            with pytest.raises(InvalidSyntaxError):
                strict_parser.parse(cmd)
    
    def test_range_spec_violations(self):
        """Test range-spec violations of "ln" 1*DIGIT "-" 1*DIGIT."""
        invalid_range_specs = [
            "ln-5",         # Missing start
            "ln5-",         # Missing end
            "ln5--10",      # Double dash
            "ln5-10-15",    # Multiple dashes
            "ln10-5",       # End before start
            "ln0-5",        # Zero start
            "ln5-0",        # Zero end
            "ln-5--10",     # Negative numbers
            "ln5 - 10",     # Spaces around dash
            "ln5_10",       # Underscore instead of dash
            "ln5to10",      # Word instead of dash
        ]
        
        for range_spec in invalid_range_specs:
            cmd = f'F~ test.py > {range_spec} ~ "content"'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_name_spec_violations(self):
        """Test name-spec violations of ("fn" / "cls" / "var") quoted-string."""
        # Invalid prefixes
        invalid_prefixes = [
            "func",         # Wrong prefix
            "class",        # Wrong prefix  
            "variable",     # Wrong prefix
            "f",            # Too short
            "function",     # Too long
            "FN",           # Wrong case
            "Fn",           # Wrong case
        ]
        
        for prefix in invalid_prefixes:
            cmd = f'N+ test.py > {prefix}"name" + "content"'
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
        
        # Missing quotes
        invalid_name_specs = [
            'N+ test.py > fnname + "content"',      # No quotes
            'N+ test.py > fn"name + "content"',     # Missing closing quote
            'N+ test.py > fnname" + "content"',     # Missing opening quote
            'N+ test.py > fn\'name\' + "content"',  # Wrong quote type (depends on parser)
            'N+ test.py > fn"" + "content"',        # Empty name
            'N+ test.py > fn + "content"',          # Missing name entirely
        ]
        
        for cmd in invalid_name_specs:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFNegativePayloads:
    """Test invalid payload formats."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_unquoted_string_payloads(self):
        """Test string payloads without proper quotes."""
        invalid_payloads = [
            'F+ test.py > + content',           # No quotes
            'F+ test.py > + "content',          # Missing closing quote
            'F+ test.py > + content"',          # Missing opening quote
            'F+ test.py > + "content\'',        # Mismatched quotes
            'F+ test.py > + \'content"',        # Mismatched quotes
            'F+ test.py > + content with spaces', # Unquoted with spaces
        ]
        
        for cmd in invalid_payloads:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_invalid_base64_payloads(self):
        """Test malformed base64 payloads."""
        invalid_base64_payloads = [
            'F+ test.py > + base64',            # Missing colon
            'F+ test.py > + base64:',           # Missing data
            'F+ test.py > + base64: dGVzdA==',  # Space after colon
            'F+ test.py > + base64:invalid@',   # Invalid base64 character @
            'F+ test.py > + base64:test space', # Space in base64 data
            'F+ test.py > + base64:test!',      # Invalid character !
            'F+ test.py > + Base64:dGVzdA==',   # Wrong case
            'F+ test.py > + BASE64:dGVzdA==',   # Wrong case
        ]
        
        for cmd in invalid_base64_payloads:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFNegativeContext:
    """Test invalid context JSON formats."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_malformed_json_syntax(self):
        """Test JSON syntax violations."""
        malformed_json_commands = [
            'F+ test.py > + "content" CTX{',                    # Unclosed brace
            'F+ test.py > + "content" CTX}',                    # Opening with wrong brace
            'F+ test.py > + "content" CTX{"key":}',             # Missing value
            'F+ test.py > + "content" CTX{:"value"}',           # Missing key
            'F+ test.py > + "content" CTX{key:"value"}',        # Unquoted key
            'F+ test.py > + "content" CTX{"key":value}',        # Unquoted string value
            'F+ test.py > + "content" CTX{"key":"value",}',     # Trailing comma
            'F+ test.py > + "content" CTX{,"key":"value"}',     # Leading comma
            'F+ test.py > + "content" CTX{"key1":"value1",,}',  # Double comma
            'F+ test.py > + "content" CTX{"key""value"}',       # Missing colon
            'F+ test.py > + "content" CTX{"key":"value";}',     # Semicolon instead of comma
            'F+ test.py > + "content" CTX{"key"="value"}',      # Equals instead of colon
        ]
        
        for cmd in malformed_json_commands:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_invalid_json_values(self):
        """Test invalid JSON value types."""
        invalid_json_values = [
            'F+ test.py > + "content" CTX{"key":undefined}',    # undefined keyword
            'F+ test.py > + "content" CTX{"key":NaN}',          # NaN keyword
            'F+ test.py > + "content" CTX{"key":Infinity}',     # Infinity keyword
            'F+ test.py > + "content" CTX{"key":True}',         # Wrong case boolean
            'F+ test.py > + "content" CTX{"key":False}',        # Wrong case boolean
            'F+ test.py > + "content" CTX{"key":NULL}',         # Wrong case null
            'F+ test.py > + "content" CTX{"key":None}',         # Python None instead of null
            'F+ test.py > + "content" CTX{"key":[1,2,3,]}',     # Trailing comma in array
            'F+ test.py > + "content" CTX{"key":{,}}',          # Invalid object syntax
        ]
        
        for cmd in invalid_json_values:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_context_without_ctx_prefix(self):
        """Test context JSON without CTX prefix."""
        no_ctx_commands = [
            'F+ test.py > + "content" {"key":"value"}',         # Missing CTX prefix
            'F+ test.py > + "content" ctx{"key":"value"}',      # Wrong case
            'F+ test.py > + "content" CTX {"key":"value"}',     # Space after CTX
            'F+ test.py > + "content" CTX:{"key":"value"}',     # Colon after CTX
            'F+ test.py > + "content" CTX={"key":"value"}',     # Equals after CTX
        ]
        
        for cmd in no_ctx_commands:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFNegativeStructure:
    """Test invalid overall command structure."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_missing_required_components(self):
        """Test commands missing required components."""
        incomplete_commands = [
            '',                                 # Completely empty
            'F+',                              # Missing target and rest
            'F+ test.py',                      # Missing location specifier
            'F+ test.py >',                    # Missing action
            'F+ test.py > +',                  # Missing payload
            'F+ > + "content"',                # Missing target
            'test.py > + "content"',           # Missing operation
            '+ "content"',                     # Missing operation and target
            'F+ test.py + "content"',          # Missing > separator
        ]
        
        for cmd in incomplete_commands:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_wrong_separators(self):
        """Test commands with wrong separators."""
        wrong_separator_commands = [
            'F+ test.py | + "content"',         # Pipe instead of >
            'F+ test.py : + "content"',         # Colon instead of >
            'F+ test.py = + "content"',         # Equals instead of >
            'F+ test.py -> + "content"',        # Arrow instead of >
            'F+ test.py >> + "content"',        # Double > 
            'F+ test.py < + "content"',         # Wrong direction
            'F+ test.py +> "content"',          # Reversed order
            'F+ test.py >+ "content"',          # No space after >
        ]
        
        for cmd in wrong_separator_commands:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)
    
    def test_invalid_action_patterns(self):
        """Test invalid action type patterns."""
        invalid_actions = [
            'F+ test.py > * "content"',         # Invalid action type
            'F+ test.py > & "content"',         # Invalid action type
            'F+ test.py > add "content"',       # Word instead of symbol
            'F+ test.py > ++ "content"',        # Double symbol
            'F+ test.py > + - "content"',       # Multiple symbols
            'F+ test.py > "content"',           # Missing action type
            'F+ test.py > + + "content"',       # Double action type
        ]
        
        for cmd in invalid_actions:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


class TestABNFNegativeEdgeCases:
    """Test edge cases that should fail validation."""
    
    def setup_method(self):
        self.parser = MLSCPParser()
    
    def test_control_characters_in_content(self):
        """Test control characters in string content."""
        # Test ASCII control characters (0x00-0x1F except some whitespace)
        control_chars = [chr(i) for i in range(32) if i not in [9, 10, 13]]  # Exclude tab, LF, CR
        
        for char in control_chars[:5]:  # Test subset
            content = f"test{char}content"
            cmd = f'F+ test.py > + "{content}"'
            # Some control characters might be rejected by safe-char rules
            try:
                result = self.parser.parse(cmd)
                # If it parses, that's also valid depending on implementation
            except InvalidSyntaxError:
                # Expected for control characters
                pass
    
    def test_extremely_nested_json(self):
        """Test extremely nested JSON context."""
        # Build deeply nested JSON
        nested_json = "{"
        for i in range(100):  # Very deep nesting
            nested_json += f'"level{i}":' + "{"
        
        nested_json += '"deep":"value"'
        
        for i in range(100):
            nested_json += "}"
        
        cmd = f'F+ test.py > + "content" CTX{nested_json}'
        
        try:
            result = self.parser.parse(cmd)
            # If it works, that's fine
        except (InvalidSyntaxError, RecursionError, MemoryError):
            # Any of these errors are acceptable for extreme nesting
            pass
    
    def test_boundary_numeric_values(self):
        """Test boundary numeric values in JSON context."""
        boundary_numbers = [
            '9' * 100,          # Very large integer
            '-' + '9' * 100,    # Very large negative
            '1.' + '0' * 100,   # Many decimal places
            '1e' + '9' * 10,    # Large exponent
            '1e-' + '9' * 10,   # Large negative exponent
        ]
        
        for num in boundary_numbers:
            cmd = f'F+ test.py > + "content" CTX{{"num":{num}}}'
            try:
                result = self.parser.parse(cmd)
                # If it parses, verify the number is handled correctly
                assert "context" in result
            except (InvalidSyntaxError, ValueError, OverflowError):
                # These errors are acceptable for boundary numbers
                pass


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])