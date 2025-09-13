#!/usr/bin/env python3
"""Minimal OptimizedMLSCPParser stub used for demos and tests.

This simple parser recognizes a few patterns used in tests:
- File add: F+ <target> > + "<content>"
- File modify: F~ <target> > ln<line> ~ "<content>"
- Variable query: V? <target> > ?
- Module query: M? <target> > ?

It returns a dictionary with keys: operation, target, location (optional), action (optional), context (optional).
"""

from typing import Dict, Any
import re

from mlscp_grammar_parser import InvalidSyntaxError


class OptimizedMLSCPParser:
	def __init__(self):
		# Precompile regexes for simple patterns
		self.re_file_add = re.compile(r'^F\+\s+(?P<target>[\w/\.\-]+)\s*>\s*\+\s*"(?P<content>.*)"$')
		self.re_file_modify = re.compile(r'^F~\s+(?P<target>[\w/\.\-]+)\s*>\s*ln(?P<line>\d+)\s*~\s*"(?P<content>.*)"$')
		self.re_var_query = re.compile(r'^V\?\s+(?P<target>[\w/\.\-]+)\s*>\s*\?$')
		self.re_mod_query = re.compile(r'^M\?\s+(?P<target>[\w/\.\-]+)\s*>\s*\?$')

	def parse(self, command: str) -> Dict[str, Any]:
		command = command.strip()

		m = self.re_file_add.match(command)
		if m:
			return {
				'operation': 'F+',
				'target': m.group('target'),
				'action': {'content': m.group('content')}
			}

		m = self.re_file_modify.match(command)
		if m:
			return {
				'operation': 'F~',
				'target': m.group('target'),
				'location': {'type': 'line', 'line': int(m.group('line'))},
				'action': {'content': m.group('content')}
			}

		m = self.re_var_query.match(command)
		if m:
			return {
				'operation': 'V?',
				'target': m.group('target')
			}

		m = self.re_mod_query.match(command)
		if m:
			return {
				'operation': 'M?',
				'target': m.group('target')
			}

		# Fallback: raise for unrecognized command to make negative tests meaningful
		raise InvalidSyntaxError(f"Unrecognized or malformed MLSCP command: {command}")
