"""Verify three complete in-place six-element absolute-value programs."""

import csv
import tempfile
import unittest
from pathlib import Path

from uvm.assembler import read_source
from uvm.codec import encode_program
from uvm.dump import write_dump
from uvm.machine import Machine
from uvm.memory import WORD_BYTES

PROJECT = Path(__file__).resolve().parents[1]
VECTOR_START = 512
VECTOR_STOP = 542
CASES = [
    ("vector_mixed", [3, 0, 5, 8, 2, 1]),
    ("vector_negative", [1, 5, 12, 25, 100, 511]),
    ("vector_nonnegative", [0, 1, 7, 42, 128, 244]),
]


class VectorTests(unittest.TestCase):
    """Use literal expected vectors, not the VM's own arithmetic."""

    def test_in_place_vectors_and_csv(self):
        """Compile, execute and independently read back all three CSV dumps."""
        with tempfile.TemporaryDirectory() as folder:
            for name, expected in CASES:
                with self.subTest(program=name):
                    source = read_source(PROJECT / f"examples/{name}.json")
                    machine = Machine(encode_program(source)).run()
                    actual = [machine.memory.read_word(address) for address in
                              range(VECTOR_START, VECTOR_STOP, WORD_BYTES)]
                    self.assertEqual(actual, expected)
                    target = Path(folder) / f"{name}.csv"
                    write_dump(machine.memory, target, VECTOR_START,
                               VECTOR_STOP)
                    with target.open(encoding="utf-8", newline="") as stream:
                        rows = list(csv.DictReader(stream))
                    self.assertEqual([int(row["value"]) for row in rows],
                                     expected)
                    self.assertEqual([int(row["address"]) for row in rows],
                                     list(range(VECTOR_START, VECTOR_STOP,
                                                WORD_BYTES)))
