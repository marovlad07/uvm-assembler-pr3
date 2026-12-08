"""Test CSV export and the documented exclusive byte-address ranges."""

import csv
import tempfile
import unittest
from pathlib import Path

from uvm.dump import parse_range, write_dump
from uvm.errors import UVMError
from uvm.memory import Memory
from uvm.spec import ADDRESS_SPACE


class DumpTests(unittest.TestCase):
    """Check range validation and actual persisted memory values."""

    def test_range_validation(self):
        """Accept decimal/hex ranges and reject invalid spans."""
        self.assertEqual(parse_range("512:542"), (512, 542))
        self.assertEqual(parse_range("0x200:0x21e"), (512, 542))
        for text in ("", "5", "1:2:3", "-1:4", "5:5", "10:5", "0:6",
                     f"{ADDRESS_SPACE}:{ADDRESS_SPACE + 5}"):
            with self.subTest(text=text), self.assertRaises(UVMError):
                parse_range(text)

    def test_csv_contents(self):
        """CSV contains signed values and the exact bytes in shared memory."""
        memory = Memory()
        memory.write_word(512, -7)
        memory.write_word(517, 12)
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "memory.csv"
            write_dump(memory, target, 512, 522)
            with target.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
        self.assertEqual([row["value"] for row in rows], ["-7", "12"])
        self.assertEqual(rows[0]["bytes"], "F9 FF FF FF FF")
