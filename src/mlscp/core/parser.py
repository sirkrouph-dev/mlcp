#!/usr/bin/env python3
"""MLSCP parser (refactored from optimized_parser_phase1).

This module implements a deterministic parser for a subset of the MLSCP ABNF used
in tests and stress suites. It returns a dictionary representing the parsed
command: operation, target, location (optional), action (optional), context (optional).
"""

import json
import re
from typing import Any, Dict, Optional

from .grammar_parser import (
    InvalidSyntaxError, 
    ValidationError,
    validate_target_length,
    validate_line_number
)


class MLSCPParser:
    """
    Deterministic parser for MLSCP commands.
    Parses a subset of the ABNF grammar and returns a structured dict.
    Handles file, variable, module, and line operations, with support for quoted/base64 payloads and CTX blocks.
    
    Args:
        strict_mode: If True (default), enforces strict ABNF compliance for LLM-to-LLM communication.
                    If False, allows permissive parsing for human usability.
    """
    def __init__(self, strict_mode: bool = True):
        self.strict_mode = strict_mode
        
        # Choose regex patterns based on strict mode
        if strict_mode:
            self._compile_strict_patterns()
        else:
            self._compile_permissive_patterns()
    
    def _compile_strict_patterns(self):
        """Compile strict regex patterns for LLM-to-LLM communication.
        Enforces exact single-space separation and canonical formatting."""
        
        # Strict file add: F+ <target> > + <content> [CTX{...}]
        self.re_file_add = re.compile(
            r"""^F\+ (?P<target>[\w/\.-]+) > \+ (?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?: CTX(?P<context>\{.*\}))?$"""
        )

        # Strict file modify: F~ <target> > ln<start>[-<end>] ~ <content> [CTX{...}]
        self.re_file_modify = re.compile(
            r"""^F~ (?P<target>[\w/\.-]+) > ln(?P<start>\d+)(?:-(?P<end>\d+))? ~ (?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?: CTX(?P<context>\{.*\}))?$"""
        )

        # Strict function operations: N+ <target> > fn"function_name" + <content> [CTX{...}]
        self.re_function_add = re.compile(
            r"""^N\+ (?P<target>[\w/\.-]+) > fn(?P<function_name>"(?:[^"\\]|\\.)*") \+ (?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?: CTX(?P<context>\{.*\}))?$"""
        )
        
        # Strict function query: N? <target> > fn"function_name" ?
        self.re_function_query = re.compile(
            r"""^N\? (?P<target>[\w/\.-]+) > fn(?P<function_name>"(?:[^"\\]|\\.)*") \?$"""
        )

        # Strict class operations: C+ <target> > cls"ClassName" + <content> [CTX{...}]
        self.re_class_add = re.compile(
            r"""^C\+ (?P<target>[\w/\.-]+) > cls(?P<class_name>"(?:[^"\\]|\\.)*") \+ (?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?: CTX(?P<context>\{.*\}))?$"""
        )

        # Strict class query: C? <target> > cls"ClassName" ?
        self.re_class_query = re.compile(
            r"""^C\? (?P<target>[\w/\.-]+) > cls(?P<class_name>"(?:[^"\\]|\\.)*") \?$"""
        )

        # Strict import add: I+ <target> > + <import_statement> [CTX{...}]
        self.re_import_add = re.compile(
            r"""^I\+ (?P<target>[\w/\.-]+) > \+ (?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?: CTX(?P<context>\{.*\}))?$"""
        )

        # Strict variable query: V? <target> > ?
        self.re_var_query = re.compile(r"^V\? (?P<target>[\w/\.-]+) > \?$")

        # Strict variable add: V+ <target> > + <content> [CTX{...}]
        self.re_var_add = re.compile(
            r"""^V\+ (?P<target>[\w/\.-]+) > \+ (?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?: CTX(?P<context>\{.*\}))?$"""
        )

        # Strict variable modify: V~ <target> > ~ <content> [CTX{...}]
        self.re_var_modify = re.compile(
            r"""^V~ (?P<target>[\w/\.-]+) > ~ (?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?: CTX(?P<context>\{.*\}))?$"""
        )

        # Strict module query: M? <target> > ?
        self.re_mod_query = re.compile(r"^M\? (?P<target>[\w/\.-]+) > \?$")

        # Strict line query: L? <target> > ln<line> ?
        self.re_line_query = re.compile(r"^L\? (?P<target>[\w/\.-]+) > ln(?P<line>\d+) \?$")
    
    def _compile_permissive_patterns(self):
        """Compile permissive regex patterns for human usability.
        Allows flexible whitespace and some formatting variations."""
        
        # Permissive file add: F+ <target> > + <content> [CTX{...}]
        self.re_file_add = re.compile(
            r"""^F\+\s+(?P<target>[\w/\.-]+)\s*>\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Permissive file modify: F~ <target> > ln<start>[-<end>] ~ <content> [CTX{...}]
        self.re_file_modify = re.compile(
            r"""^F~\s+(?P<target>[\w/\.-]+)\s*>\s*ln(?P<start>\d+)(?:-(?P<end>\d+))?\s*~\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Permissive function operations: N+ <target> > fn"function_name" + <content> [CTX{...}]
        self.re_function_add = re.compile(
            r"""^N\+\s+(?P<target>[\w/\.-]+)\s*>\s*fn(?P<function_name>"(?:[^"\\]|\\.)*")\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )
        
        # Permissive function query: N? <target> > fn"function_name" ?
        self.re_function_query = re.compile(
            r"""^N\?\s+(?P<target>[\w/\.-]+)\s*>\s*fn(?P<function_name>"(?:[^"\\]|\\.)*")\s*\?$"""
        )

        # Permissive class operations: C+ <target> > cls"ClassName" + <content> [CTX{...}]
        self.re_class_add = re.compile(
            r"""^C\+\s+(?P<target>[\w/\.-]+)\s*>\s*cls(?P<class_name>"(?:[^"\\]|\\.)*")\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Permissive class query: C? <target> > cls"ClassName" ?
        self.re_class_query = re.compile(
            r"""^C\?\s+(?P<target>[\w/\.-]+)\s*>\s*cls(?P<class_name>"(?:[^"\\]|\\.)*")\s*\?$"""
        )

        # Permissive import add: I+ <target> > + <import_statement> [CTX{...}]
        self.re_import_add = re.compile(
            r"""^I\+\s+(?P<target>[\w/\.-]+)\s*>\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Permissive variable query: V? <target> > ?
        self.re_var_query = re.compile(r"^V\?\s+(?P<target>[\w/\.-]+)\s*>\s*\?$")

        # Permissive variable add: V+ <target> > + <content> [CTX{...}]
        self.re_var_add = re.compile(
            r"""^V\+\s+(?P<target>[\w/\.-]+)\s*>\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Permissive variable modify: V~ <target> > ~ <content> [CTX{...}]
        self.re_var_modify = re.compile(
            r"""^V~\s+(?P<target>[\w/\.-]+)\s*>\s*~\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Permissive module query: M? <target> > ?
        self.re_mod_query = re.compile(r"^M\?\s+(?P<target>[\w/\.-]+)\s*>\s*\?$")

        # Permissive line query: L? <target> > ln<line> ?
        self.re_line_query = re.compile(r"^L\?\s+(?P<target>[\w/\.-]+)\s*>\s*ln(?P<line>\d+)\s*>?\s*\?$")

    def parse(self, command: str) -> Dict[str, Any]:
        """
        Parse an MLSCP command string into a structured dictionary.
        Raises InvalidSyntaxError or ValidationError on malformed input.
        """
        command = command.strip()

        # File add: F+ <target> > + <content> [CTX{...}]
        m = self.re_file_add.match(command)
        if m:
            content = m.group("content")
            context = m.groupdict().get("context")
            content = self._strip_quotes(content)
            # Remove base64: prefix if present
            if content.startswith("base64:"):
                content = content[len("base64:"):]
            target = m.group("target")
            validate_target_length(target)
            parsed: Dict[str, Any] = {
                "operation": "F+",
                "target": target,
                "action": {"content": content}
            }
            if context:
                parsed["context"] = self._parse_context(context)
            return parsed

        # File modify: F~ <target> > ln<start>[-<end>] ~ <content> [CTX{...}]
        m = self.re_file_modify.match(command)
        if m:
            content = m.group("content")
            content = self._strip_quotes(content)
            if content.startswith("base64:"):
                content = content[len("base64:"):]
            start = int(m.group("start"))
            end = m.group("end")
            target = m.group("target")
            validate_target_length(target)
            
            # Strict mode validations for LLM users
            if self.strict_mode:
                if start == 0:
                    raise InvalidSyntaxError(
                        f"Line numbers start at 1. Use ln1 for first line, not ln0."
                    )
                if end and int(end) == 0:
                    raise InvalidSyntaxError(
                        f"Line numbers start at 1. Use ln1 for first line, not ln0."
                    )
                if end and start > int(end):
                    raise InvalidSyntaxError(
                        f"Range start ({start}) must be <= end ({end}). "
                        f"Did you mean ln{end}-{start}?"
                    )
            
            # Support both single line and range
            if end:
                location = {"type": "range", "start": start, "end": int(end)}
            else:
                location = {"type": "line", "line": start}
            context = m.groupdict().get("context")
            parsed = {
                "operation": "F~",
                "target": target,
                "location": location,
                "action": {"content": content}
            }
            if context:
                parsed["context"] = self._parse_context(context)
            return parsed

        # Function add: N+ <target> > fn"function_name" + <content> [CTX{...}]
        m = self.re_function_add.match(command)
        if m:
            content = self._strip_quotes(m.group("content"))
            if content.startswith("base64:"):
                content = content[len("base64:"):]
            function_name = self._strip_quotes(m.group("function_name"))
            if not function_name.strip():
                raise InvalidSyntaxError("Function name cannot be empty")
            context = m.groupdict().get("context")
            parsed = {
                "operation": "N+",
                "target": m.group("target"),
                "location": {"type": "function", "name": function_name},
                "action": {"content": content}
            }
            if context:
                parsed["context"] = self._parse_context(context)
            return parsed

        # Function query: N? <target> > fn"function_name" ?
        m = self.re_function_query.match(command)
        if m:
            function_name = self._strip_quotes(m.group("function_name"))
            if not function_name.strip():
                raise InvalidSyntaxError("Function name cannot be empty")
            return {
                "operation": "N?",
                "target": m.group("target"),
                "location": {"type": "function", "name": function_name}
            }

        # Class add: C+ <target> > cls"ClassName" + <content> [CTX{...}]
        m = self.re_class_add.match(command)
        if m:
            content = self._strip_quotes(m.group("content"))
            if content.startswith("base64:"):
                content = content[len("base64:"):]
            class_name = self._strip_quotes(m.group("class_name"))
            context = m.groupdict().get("context")
            parsed = {
                "operation": "C+",
                "target": m.group("target"),
                "location": {"type": "class", "name": class_name},
                "action": {"content": content}
            }
            if context:
                parsed["context"] = self._parse_context(context)
            return parsed

        # Class query: C? <target> > cls"ClassName" ?
        m = self.re_class_query.match(command)
        if m:
            class_name = self._strip_quotes(m.group("class_name"))
            return {
                "operation": "C?",
                "target": m.group("target"),
                "location": {"type": "class", "name": class_name}
            }

        # Import add: I+ <target> > + <import_statement> [CTX{...}]
        m = self.re_import_add.match(command)
        if m:
            content = self._strip_quotes(m.group("content"))
            if content.startswith("base64:"):
                content = content[len("base64:"):]
            context = m.groupdict().get("context")
            parsed = {
                "operation": "I+",
                "target": m.group("target"),
                "action": {"content": content}
            }
            if context:
                parsed["context"] = self._parse_context(context)
            return parsed

        # Variable query: V? <target> > ?
        m = self.re_var_query.match(command)
        if m:
            return {
                "operation": "V?",
                "target": m.group("target")
            }

        # Variable add: V+ <target> > + <content> [CTX{...}]
        m = self.re_var_add.match(command)
        if m:
            content = self._strip_quotes(m.group("content"))
            if content.startswith("base64:"):
                content = content[len("base64:"):]
            context = m.groupdict().get("context")
            parsed = {"operation": "V+", "target": m.group("target"), "action": {"content": content}}
            if context:
                parsed["context"] = self._parse_context(context)
            return parsed

        # Variable modify: V~ <target> > ~ <content> [CTX{...}]
        m = self.re_var_modify.match(command)
        if m:
            content = self._strip_quotes(m.group("content"))
            if content.startswith("base64:"):
                content = content[len("base64:"):]
            context = m.groupdict().get("context")
            parsed = {"operation": "V~", "target": m.group("target"), "action": {"content": content}}
            if context:
                parsed["context"] = self._parse_context(context)
            return parsed

        # Module query: M? <target> > ?
        m = self.re_mod_query.match(command)
        if m:
            return {
                "operation": "M?",
                "target": m.group("target")
            }

        # Line query: L? <target> > ln<line> ?
        m = self.re_line_query.match(command)
        if m:
            line_no = int(m.group("line"))
            
            # Strict mode validation for LLM users
            if self.strict_mode and line_no == 0:
                raise InvalidSyntaxError(
                    f"Line numbers start at 1. Use ln1 for first line, not ln0."
                )
            
            validate_line_number(line_no)
            return {
                "operation": "L?",
                "target": m.group("target"),
                "location": {"type": "line", "line": line_no}
            }

        # If no pattern matched, raise error with LLM-optimized suggestions
        if self.strict_mode:
            # Provide specific suggestions for LLM training
            suggestion = self._generate_llm_error_suggestion(command)
            raise InvalidSyntaxError(f"Unrecognized or malformed MLSCP command: {command}\n{suggestion}")
        else:
            raise InvalidSyntaxError(f"Unrecognized or malformed MLSCP command: {command}")
    
    def _generate_llm_error_suggestion(self, command: str) -> str:
        """Generate specific error suggestions for LLM training."""
        # Check for common spacing issues
        if 'F+' in command and ' > ' not in command:
            return "Suggestion: Use exact spacing 'F+ target > + content'"
        if 'V?' in command and ' > ?' not in command:
            return "Suggestion: Use exact spacing 'V? target > ?'"
        if 'L?' in command and ' > ln' not in command:
            return "Suggestion: Use exact spacing 'L? target > ln# ?'"
        
        # Check for range order issues
        if 'ln' in command and '-' in command:
            import re
            range_match = re.search(r'ln(\d+)-(\d+)', command)
            if range_match:
                start, end = int(range_match.group(1)), int(range_match.group(2))
                if start > end:
                    return f"Suggestion: Use correct range order 'ln{end}-{start}' instead of 'ln{start}-{end}'"
        
        # Check for line zero
        if 'ln0' in command:
            return "Suggestion: Line numbers start at 1. Use 'ln1' for first line."
        
        return "Suggestion: Check operation format, spacing, and ABNF compliance."

    def _strip_quotes(self, s: str) -> str:
        """
        Remove surrounding single or double quotes from a string, if present.
        Also properly handle escaped quotes within the string.
        """
        if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
            # Remove outer quotes and unescape inner quotes
            content = s[1:-1]
            # Unescape quotes: \" becomes " and \' becomes '
            if s.startswith('"'):
                content = content.replace('\\"', '"').replace('\\\\', '\\')
            else:
                content = content.replace("\\'", "'").replace('\\\\', '\\')
            return content
        return s

    def _parse_context(self, ctx_str: str) -> Optional[Dict[str, Any]]:
        """
        Parse the CTX{...} context block as JSON.
        Raises InvalidSyntaxError if the JSON is invalid.
        """
        # Check for invalid JSON extensions that Python accepts but aren't standard
        invalid_patterns = ['NaN', 'Infinity', '-Infinity', 'undefined']
        for pattern in invalid_patterns:
            if pattern in ctx_str:
                raise InvalidSyntaxError(f"Invalid CTX JSON: {ctx_str}")
        
        try:
            result = json.loads(ctx_str)
            # Additional validation for non-finite numbers 
            def validate_json_values(obj):
                if isinstance(obj, dict):
                    for value in obj.values():
                        validate_json_values(value)
                elif isinstance(obj, list):
                    for item in obj:
                        validate_json_values(item)
                elif isinstance(obj, float):
                    if not isinstance(obj, (int, float)) or obj != obj or obj == float('inf') or obj == float('-inf'):
                        raise ValueError("Non-finite number not allowed")
            
            validate_json_values(result)
            return result
        except Exception as e:
            raise InvalidSyntaxError(f"Invalid CTX JSON: {ctx_str}") from e


def parse(command: str) -> Dict[str, Any]:
    """
    Convenience function to parse an MLSCP command using the default parser.
    Returns a structured dictionary.
    """
    return MLSCPParser().parse(command)
