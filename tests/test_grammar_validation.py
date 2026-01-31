#!/usr/bin/env python3
"""Test grammar validation - verify implementation matches ABNF specification."""

import pytest
from src.mlscp.core.parser import MLSCPParser
from src.mlscp.core.grammar_parser import (
    InvalidSyntaxError, 
    ValidationError, 
    format_error_response,
    ERROR_CODES
)


class TestGrammarValidation:
    """Test cases to verify parser implementation matches ABNF grammar."""
    
    def setup_method(self):
        """Set up parser for each test."""
        self.parser = MLSCPParser()
    
    def test_valid_file_operations(self):
        """Test valid file operations match ABNF specification."""
        # F+ operation with quoted string
        result = self.parser.parse('F+ s/co > + "retry logic"')
        assert result["operation"] == "F+"
        assert result["target"] == "s/co"
        assert result["action"]["content"] == "retry logic"
        
        # F+ operation with base64 payload
        result = self.parser.parse('F+ s/co > + base64:dGVzdA==')
        assert result["operation"] == "F+"
        assert result["action"]["content"] == "dGVzdA=="
        
        # F~ operation with line location
        result = self.parser.parse('F~ s/co > ln47 ~ "new code"')
        assert result["operation"] == "F~"
        assert result["location"]["type"] == "line"
        assert result["location"]["line"] == 47
        
        # F~ operation with range location
        result = self.parser.parse('F~ s/co > ln10-20 ~ "replacement"')
        assert result["operation"] == "F~"
        assert result["location"]["type"] == "range"
        assert result["location"]["start"] == 10
        assert result["location"]["end"] == 20
    
    def test_valid_variable_operations(self):
        """Test variable operations match ABNF."""
        # V? query
        result = self.parser.parse('V? s/co > ?')
        assert result["operation"] == "V?"
        assert result["target"] == "s/co"
        
        # V+ add
        result = self.parser.parse('V+ s/co > + "value"')
        assert result["operation"] == "V+"
        assert result["action"]["content"] == "value"
        
        # V~ modify
        result = self.parser.parse('V~ s/co > ~ "new_value"')
        assert result["operation"] == "V~"
        assert result["action"]["content"] == "new_value"
    
    def test_valid_module_operations(self):
        """Test module operations match ABNF."""
        result = self.parser.parse('M? s/co > ?')
        assert result["operation"] == "M?"
        assert result["target"] == "s/co"
    
    def test_valid_line_operations(self):
        """Test line operations match ABNF."""
        result = self.parser.parse('L? s/co > ln42 ?')
        assert result["operation"] == "L?"
        assert result["location"]["type"] == "line"
        assert result["location"]["line"] == 42
    
    def test_context_blocks(self):
        """Test CTX blocks match ABNF json-object specification."""
        # Simple context
        result = self.parser.parse('F+ s/co > + "code" CTX{"intent":"test"}')
        assert result["context"]["intent"] == "test"
        
        # Complex context with numbers and booleans
        result = self.parser.parse('F+ s/co > + "code" CTX{"priority": 1, "active": true}')
        assert result["context"]["priority"] == 1
        assert result["context"]["active"] is True
        
        # Nested objects
        result = self.parser.parse('F+ s/co > + "code" CTX{"meta": {"version": "1.0"}}')
        assert result["context"]["meta"]["version"] == "1.0"
    
    def test_target_validation(self):
        """Test target validation matches ABNF constraints."""
        # Valid targets with different characters
        valid_targets = [
            "s/co",
            "src/chain_orchestrator.py", 
            "utils/file-manager",
            "test_123"
        ]
        
        for target in valid_targets:
            result = self.parser.parse(f'F+ {target} > + "test"')
            assert result["target"] == target
        
        # Target too long (>50 chars per ABNF constraint)
        long_target = "a" * 51
        with pytest.raises(ValidationError) as exc_info:
            self.parser.parse(f'F+ {long_target} > + "test"')
        assert "Target too long" in str(exc_info.value)
    
    def test_line_number_validation(self):
        """Test line number validation matches ABNF constraints."""
        # Valid line numbers
        result = self.parser.parse('L? s/co > ln1 ?')
        assert result["location"]["line"] == 1
        
        result = self.parser.parse('L? s/co > ln999 ?')
        assert result["location"]["line"] == 999
        
        # Invalid line number (< 1) - strict mode gives helpful error
        with pytest.raises(InvalidSyntaxError) as exc_info:
            self.parser.parse('L? s/co > ln0 ?')
        assert "ln0" in str(exc_info.value) or "line" in str(exc_info.value).lower()
    
    def test_quote_handling(self):
        """Test both single and double quotes per ABNF quoted-string."""
        # Double quotes
        result = self.parser.parse('F+ s/co > + "double quoted"')
        assert result["action"]["content"] == "double quoted"
        
        # Single quotes
        result = self.parser.parse("F+ s/co > + 'single quoted'")
        assert result["action"]["content"] == "single quoted"
    
    def test_base64_payload_format(self):
        """Test base64 payload format matches ABNF base64-payload."""
        # Valid base64 
        result = self.parser.parse('F+ s/co > + base64:SGVsbG8gV29ybGQ=')
        assert result["action"]["content"] == "SGVsbG8gV29ybGQ="
        
        # With padding
        result = self.parser.parse('F+ s/co > + base64:dGVzdA==')
        assert result["action"]["content"] == "dGVzdA=="
    
    def test_error_handling(self):
        """Test error handling matches ABNF error-response format."""
        # Test InvalidSyntaxError formatting
        try:
            self.parser.parse("INVALID COMMAND")
        except InvalidSyntaxError as e:
            error_response = format_error_response(e.error_code, e.message)
            assert error_response["error_code"] == "syntax"
            assert "INVALID COMMAND" in error_response["error_message"]
            assert error_response["formatted"].startswith("ERR syntax")
        
        # Test ValidationError formatting  
        try:
            self.parser.parse(f'F+ {"x" * 51} > + "test"')
        except ValidationError as e:
            error_response = format_error_response(e.error_code, e.message)
            assert error_response["error_code"] == "validation"
            assert "Target too long" in error_response["error_message"]
    
    def test_error_codes_constants(self):
        """Test error codes match ABNF error-code specification."""
        expected_codes = {"syntax", "validation", "not-found", "collision", "timeout"}
        actual_codes = set(ERROR_CODES.values())
        assert actual_codes == expected_codes
    
    def test_whitespace_handling(self):
        """Test whitespace handling is consistent with ABNF SP definition."""
        # Use permissive mode to test flexible whitespace
        permissive_parser = MLSCPParser(strict_mode=False)
        
        # Normal spacing
        result1 = permissive_parser.parse('F+ s/co > + "test"')
        
        # Extra spaces (allowed in permissive mode)
        result2 = permissive_parser.parse('F+  s/co  >  +  "test"')
        
        # Should parse the same
        assert result1["operation"] == result2["operation"]
        assert result1["target"] == result2["target"]
        assert result1["action"]["content"] == result2["action"]["content"]
    
    def test_malformed_commands(self):
        """Test malformed commands raise appropriate errors."""
        malformed_commands = [
            "",  # Empty
            "F+",  # Incomplete  
            "F+ > + test",  # Missing target
            "F+ target >",  # Missing action
            "X+ target > + test",  # Invalid operation
            "F+ target > X test",  # Invalid action operator
        ]
        
        for cmd in malformed_commands:
            with pytest.raises(InvalidSyntaxError):
                self.parser.parse(cmd)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])