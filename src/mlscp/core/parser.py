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
    """
    def __init__(self):
        # Regex for file add: F+ <target> > + <content> [CTX{...}]
        self.re_file_add = re.compile(
            r"""^F\+\s+(?P<target>[\w/\.-]+)\s*>\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Regex for file modify: F~ <target> > ln<start>[-<end>] ~ <content> [CTX{...}]
        self.re_file_modify = re.compile(
            r"""^F~\s+(?P<target>[\w/\.-]+)\s*>\s*ln(?P<start>\d+)(?:-(?P<end>\d+))?\s*~\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Function operations: N+ <target> > fn"function_name" + <content> [CTX{...}]
        self.re_function_add = re.compile(
            r"""^N\+\s+(?P<target>[\w/\.-]+)\s*>\s*fn(?P<function_name>"(?:[^"\\]|\\.)*")\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )
        
        # Function query: N? <target> > fn"function_name" ?
        self.re_function_query = re.compile(
            r"""^N\?\s+(?P<target>[\w/\.-]+)\s*>\s*fn(?P<function_name>"(?:[^"\\]|\\.)*")\s*\?$"""
        )

        # Class operations: C+ <target> > cls"ClassName" + <content> [CTX{...}]  
        self.re_class_add = re.compile(
            r"""^C\+\s+(?P<target>[\w/\.-]+)\s*>\s*cls(?P<class_name>"(?:[^"\\]|\\.)*")\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )
        
        # Class query: C? <target> > cls"ClassName" ?
        self.re_class_query = re.compile(
            r"""^C\?\s+(?P<target>[\w/\.-]+)\s*>\s*cls(?P<class_name>"(?:[^"\\]|\\.)*")\s*\?$"""
        )

        # Import operations: I+ <target> > + <import_statement> [CTX{...}]
        self.re_import_add = re.compile(
            r"""^I\+\s+(?P<target>[\w/\.-]+)\s*>\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )

        # Regex for variable query: V? <target> > ?
        self.re_var_query = re.compile(r"^V\?\s+(?P<target>[\w/\.-]+)\s*>\s*\?$")
        # Regex for variable add: V+ <target> > + <content> [CTX{...}]
        self.re_var_add = re.compile(
            r"""^V\+\s+(?P<target>[\w/\.-]+)\s*>\s*\+\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )
        # Regex for variable modify: V~ <target> > ~ <content> [CTX{...}]
        self.re_var_modify = re.compile(
            r"""^V~\s+(?P<target>[\w/\.-]+)\s*>\s*~\s*(?P<content>(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|base64:[A-Za-z0-9+/=]+))(?:\s+CTX(?P<context>\{.*\}))?$"""
        )
        # Regex for module query: M? <target> > ?
        self.re_mod_query = re.compile(r"^M\?\s+(?P<target>[\w/\.-]+)\s*>\s*\?$")
        # Regex for line query: L? <target> > ln<line> ?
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
            validate_line_number(line_no)
            return {
                "operation": "L?",
                "target": m.group("target"),
                "location": {"type": "line", "line": line_no}
            }

        # If no pattern matched, raise error
        raise InvalidSyntaxError(f"Unrecognized or malformed MLSCP command: {command}")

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
        try:
            return json.loads(ctx_str)
        except Exception as e:
            raise InvalidSyntaxError(f"Invalid CTX JSON: {ctx_str}") from e


def parse(command: str) -> Dict[str, Any]:
    """
    Convenience function to parse an MLSCP command using the default parser.
    Returns a structured dictionary.
    """
    return MLSCPParser().parse(command)
