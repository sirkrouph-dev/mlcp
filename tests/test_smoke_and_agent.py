import unittest
import time

from agent_communication import MLSCPAgent
from optimized_parser_phase1 import OptimizedMLSCPParser
from protocol_validator import MLSCPProtocolValidator


class SmokeTests(unittest.TestCase):
    def test_imports_and_parser(self):
        # Ensure key modules import and parser parses a known command
        parser = OptimizedMLSCPParser()
        parsed = parser.parse('F+ utils.py > + "def helper(): pass"')
        self.assertEqual(parsed.get('operation'), 'F+')
        self.assertEqual(parsed.get('target'), 'utils.py')

    def test_agent_send_and_receive(self):
        alpha = MLSCPAgent('alpha', 'Alpha')
        beta = MLSCPAgent('beta', 'Beta')

        msg = alpha.send_command(beta, 'F+ utils.py > + "def helper(): pass"')
        self.assertIsNotNone(msg.response)
        self.assertEqual(msg.response.get('status'), 'success')


class ProtocolTests(unittest.TestCase):
    def test_token_savings_estimate(self):
        validator = MLSCPProtocolValidator()
        mlscp_cmd = 'F+ utils.py > + "def helper(): pass"'
        nl_equiv = validator.generate_natural_language_equivalent(mlscp_cmd)

        # Very small token counting heuristic used in code: len//4
        mlscp_tokens = validator.count_tokens(mlscp_cmd)
        nl_tokens = validator.count_tokens(nl_equiv)

        # MLSCP should be more token-efficient than a verbose NL equivalent
        self.assertLessEqual(mlscp_tokens, nl_tokens)

    def test_token_savings_percentage(self):
        validator = MLSCPProtocolValidator()
        mlscp_cmd = 'F+ utils.py > + "def helper(): pass"'
        nl_equiv = validator.generate_natural_language_equivalent(mlscp_cmd)

        mlscp_tokens = validator.count_tokens(mlscp_cmd)
        nl_tokens = validator.count_tokens(nl_equiv)

        # Expect at least 10% token savings for compact MLSCP vs natural language
        if nl_tokens > 0:
            savings = (nl_tokens - mlscp_tokens) / nl_tokens * 100
            self.assertGreaterEqual(savings, 10)


class NegativeAndStressTests(unittest.TestCase):
    def test_negative_parsing_raises(self):
        parser = OptimizedMLSCPParser()
        with self.assertRaises(Exception):
            parser.parse('THIS IS NOT A VALID COMMAND')

    def test_stress_randomized_commands(self):
        parser = OptimizedMLSCPParser()
        # Small randomized set of valid/invalid commands
        commands = [
            'F+ utils.py > + "a=1"',
            'F~ core.py > ln10 ~ "x=2"',
            'V? db/cfg > ?',
            'M? auth/mod > ?',
            'INVALID COMMAND',
            'F+ src/main.py > + "print(1)"'
        ]

        successes = 0
        attempts = 100
        import random

        start = time.perf_counter()
        for _ in range(attempts):
            cmd = random.choice(commands)
            try:
                parsed = parser.parse(cmd)
                successes += 1
            except Exception:
                pass
        duration_ms = (time.perf_counter() - start) * 1000

        success_rate = successes / attempts * 100
        # Expect at least 60% parse success in our randomized set
        self.assertGreaterEqual(success_rate, 60)


if __name__ == '__main__':
    unittest.main()
