"""Validate the JSON language and the assignment's four field examples."""

import json
import unittest
from pathlib import Path

from uvm.assembler import parse_source, read_source
from uvm.errors import UVMError
from uvm.spec import ADDRESS_SPACE, CONSTANT_MAX, CONSTANT_MIN

PROJECT = Path(__file__).resolve().parents[1]


class AssemblerTests(unittest.TestCase):
    """Check real source parsing rather than duplicating parser logic."""

    def test_specification_fields(self):
        """All four source instructions reproduce the required A/B fields."""
        program = read_source(PROJECT / "examples/specification.json")
        expected = [{"A": 241, "B": 244}, {"A": 173, "B": 165},
                    {"A": 116, "B": 454}, {"A": 218}]
        self.assertEqual([instruction.fields() for instruction in program],
                         expected)

    def test_invalid_source(self):
        """Reject invalid syntax, commands, operands and unexpected fields."""
        cases = ["{", "[]", "{}", '[{"op":"abs","op":"abs"}]']
        records = [None, {"op": "unknown"}, {"op": []},
                   {"op": "load_const", "value": True},
                   {"op": "read", "address": -1},
                   {"op": "read", "address": ADDRESS_SPACE},
                   {"op": "abs", "address": 1},
                   {"op": "load_const", "value": CONSTANT_MIN - 1},
                   {"op": "load_const", "value": CONSTANT_MAX + 1}]
        cases.extend(json.dumps([record]) for record in records)
        for source in cases:
            with self.subTest(source=source), self.assertRaises(UVMError):
                parse_source(source)

    def test_signed_constant_limits(self):
        """Both signed 21-bit endpoint constants are accepted."""
        for value in (CONSTANT_MIN, CONSTANT_MAX):
            source = json.dumps([{"op": "load_const", "value": value}])
            self.assertEqual(parse_source(source)[0].operand, value)
