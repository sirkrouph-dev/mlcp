import unittest

import pytest

from mlscp_grammar_parser import InvalidSyntaxError, ValidationError
from mlscp_parser import MLSCPParser


class ABNFTests(unittest.TestCase):
    def setUp(self):
        self.parser = MLSCPParser()

    # Positive cases (should parse)
    def test_positive_file_add_simple(self):
        cmd = 'F+ src/app.py > + "print("ok")"'
        parsed = self.parser.parse(cmd)
        assert parsed["operation"] == "F+"

    def test_positive_file_add_single_quotes(self):
        cmd = "F+ utils/helpers.py > + 'def f(): pass'"
        parsed = self.parser.parse(cmd)
        assert parsed["operation"] == "F+"

    def test_positive_file_modify_line(self):
        cmd = 'F~ src/main.py > ln10 ~ "x=1"'
        parsed = self.parser.parse(cmd)
        assert parsed["operation"] == "F~"
        assert parsed["location"]["type"] == "line"

    def test_positive_file_modify_range(self):
        cmd = 'F~ src/main.py > ln1-3 ~ "replaced"'
        parsed = self.parser.parse(cmd)
        assert parsed["location"]["type"] == "range"

    def test_positive_var_query(self):
        cmd = "V? db/cfg > ?"
        parsed = self.parser.parse(cmd)
        assert parsed["operation"] == "V?"

    def test_positive_module_query(self):
        cmd = "M? auth/mod > ?"
        parsed = self.parser.parse(cmd)
        assert parsed["operation"] == "M?"

    def test_positive_line_query(self):
        cmd = "L? src/app > ln42 > ?"
        parsed = self.parser.parse(cmd)
        assert parsed["operation"] == "L?"

    def test_positive_base64_payload(self):
        cmd = "F+ binary.dat > + base64:dGVzdA=="
        parsed = self.parser.parse(cmd)
        assert parsed["action"]["content"] == "dGVzdA=="

    def test_positive_context_json(self):
        cmd = 'F+ target > + "c" CTX{"intent":"test","priority":"high"}'
        parsed = self.parser.parse(cmd)
        assert "context" in parsed

    # Negative cases (should raise InvalidSyntaxError or ValidationError)
    def test_negative_missing_action(self):
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse("F+ file.txt >")

    def test_negative_bad_operation(self):
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse('Z+ file > + "x"')

    def test_negative_target_chars(self):
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse('F+ bad@target > + "x"')

    def test_negative_line_zero(self):
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse("L? src > ln0 > ?")

    def test_negative_range_invalid(self):
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse('F~ src > ln5- > "x"')

    def test_negative_unclosed_quote(self):
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse('F+ src > + "unclosed')

    def test_negative_context_invalid_json(self):
        with pytest.raises(InvalidSyntaxError):
            self.parser.parse('F+ target > + "c" CTX{invalid}')

    def test_negative_target_too_long(self):
        long_target = "a"*51
        with pytest.raises(ValidationError):
            self.parser.parse(f'F+ {long_target} > + "x"')


if __name__ == "__main__":
    unittest.main()
