"""Check real instruction execution against shared-memory expectations."""

import unittest
from pathlib import Path

from uvm.assembler import read_source
from uvm.codec import encode_program
from uvm.errors import UVMError
from uvm.machine import Machine
from uvm.memory import Memory, WORD_BYTES
from uvm.spec import ADDRESS_SPACE, WORD_MAX, WORD_MIN, Instruction, Opcode

PROJECT = Path(__file__).resolve().parents[1]
SOURCE_ADDRESS = 512
TARGET_ADDRESS = 768
COPY_VALUES = [4, -2, 0, 17, -9, 6]


class MemoryTests(unittest.TestCase):
    """Verify signed data, sparse reads and byte-address limits."""

    def test_signed_words_and_zero_fill(self):
        """The signed data-word endpoints survive a write/read cycle."""
        memory = Memory()
        self.assertEqual(memory.read_word(SOURCE_ADDRESS), 0)
        for value in (WORD_MIN, -1, 0, WORD_MAX):
            memory.write_word(SOURCE_ADDRESS, value)
            self.assertEqual(memory.read_word(SOURCE_ADDRESS), value)

    def test_memory_boundaries(self):
        """Reject wrapping reads, writes and data overflow."""
        memory = Memory()
        memory.write_word(ADDRESS_SPACE - WORD_BYTES, WORD_MAX)
        self.assertEqual(memory.read_word(ADDRESS_SPACE - WORD_BYTES), WORD_MAX)
        for address in (-1, ADDRESS_SPACE - WORD_BYTES + 1):
            with self.subTest(address=address), self.assertRaises(UVMError):
                memory.read_word(address)
        for value in (WORD_MIN - 1, WORD_MAX + 1, True):
            with self.subTest(value=value), self.assertRaises(UVMError):
                memory.write_word(SOURCE_ADDRESS, value)


class MachineTests(unittest.TestCase):
    """Run compiled programs through the actual fetch/decode loop."""

    def test_copy_array(self):
        """The stage-three program copies six signed words to new addresses."""
        source = read_source(PROJECT / "examples/copy.json")
        machine = Machine(encode_program(source)).run()
        for index, value in enumerate(COPY_VALUES):
            offset = index * WORD_BYTES
            self.assertEqual(machine.memory.read_word(SOURCE_ADDRESS + offset),
                             value)
            self.assertEqual(machine.memory.read_word(TARGET_ADDRESS + offset),
                             value)

    def test_code_and_data_share_memory(self):
        """A store can alter the next instruction fetched by the machine."""
        changed_address = 2 * WORD_BYTES
        program = [Instruction(Opcode.LOAD_CONST, int(Opcode.LOAD_CONST)),
                   Instruction(Opcode.WRITE, changed_address),
                   Instruction(Opcode.LOAD_CONST, 7)]
        machine = Machine(encode_program(program)).run()
        self.assertEqual(machine.accumulator, 0)
        self.assertEqual(machine.memory.read_bytes(changed_address, WORD_BYTES),
                         bytes.fromhex("F1 00 00 00 00"))

    def test_incomplete_program(self):
        """Empty and truncated programs fail before execution."""
        for data in (b"", b"\xf1"):
            with self.subTest(data=data), self.assertRaises(UVMError):
                Machine(data)
