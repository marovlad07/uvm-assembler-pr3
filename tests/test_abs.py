"""Check that abs dereferences its accumulator and stores correct results."""

import unittest
from pathlib import Path

from uvm.assembler import read_source
from uvm.codec import encode_program
from uvm.errors import UVMError
from uvm.machine import Machine
from uvm.spec import WORD_MIN, Instruction, Opcode

PROJECT = Path(__file__).resolve().parents[1]
INPUT_ADDRESS = 512
OUTPUT_ADDRESS = 517


class AbsTests(unittest.TestCase):
    """Test positive, zero, negative and invalid indirect operands."""

    def test_indirect_values(self):
        """abs uses memory[accumulator], not abs(accumulator) itself."""
        program = encode_program([
            Instruction(Opcode.LOAD_CONST, INPUT_ADDRESS),
            Instruction(Opcode.ABS), Instruction(Opcode.WRITE, OUTPUT_ADDRESS),
        ])
        for value, expected in [(-21, 21), (0, 0), (45, 45)]:
            with self.subTest(value=value):
                machine = Machine(program)
                machine.memory.write_word(INPUT_ADDRESS, value)
                machine.run()
                self.assertEqual(machine.memory.read_word(OUTPUT_ADDRESS),
                                 expected)
                self.assertEqual(machine.accumulator, expected)

    def test_single_program(self):
        """The complete JSON example writes the positive result to memory."""
        source = read_source(PROJECT / "examples/abs_single.json")
        machine = Machine(encode_program(source)).run()
        self.assertEqual(machine.memory.read_word(INPUT_ADDRESS), -21)
        self.assertEqual(machine.memory.read_word(OUTPUT_ADDRESS), 21)

    def test_invalid_pointer(self):
        """A negative accumulator cannot be used as a memory address."""
        program = [Instruction(Opcode.LOAD_CONST, -1), Instruction(Opcode.ABS)]
        with self.assertRaisesRegex(UVMError, "пределы памяти"):
            Machine(encode_program(program)).run()

    def test_result_write_overflow(self):
        """Writing abs(minimum signed word) fails instead of wrapping."""
        program = [Instruction(Opcode.LOAD_CONST, INPUT_ADDRESS),
                   Instruction(Opcode.ABS),
                   Instruction(Opcode.WRITE, OUTPUT_ADDRESS)]
        machine = Machine(encode_program(program))
        machine.memory.write_word(INPUT_ADDRESS, WORD_MIN)
        with self.assertRaisesRegex(UVMError, "40 бит"):
            machine.run()
