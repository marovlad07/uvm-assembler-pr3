"""Compare binary commands with independent specification byte strings."""

import unittest

from uvm.codec import decode_instruction, encode_instruction, encode_program
from uvm.errors import UVMError
from uvm.spec import (
    ADDRESS_SPACE, CONSTANT_MAX, CONSTANT_MIN, INSTRUCTION_BYTES,
    Instruction, Opcode,
)


class CodecTests(unittest.TestCase):
    """Check exact examples, boundaries and malformed machine commands."""

    def test_exact_specification_bytes(self):
        """All four required instruction encodings match byte for byte."""
        cases = [
            (Instruction(Opcode.LOAD_CONST, 244), "F1 F4 00 00 00"),
            (Instruction(Opcode.READ, 165), "AD A5 00 00 00"),
            (Instruction(Opcode.WRITE, 454), "74 C6 01 00 00"),
            (Instruction(Opcode.ABS), "DA 00 00 00 00"),
        ]
        for instruction, expected in cases:
            with self.subTest(instruction=instruction):
                self.assertEqual(encode_instruction(instruction),
                                 bytes.fromhex(expected))
                self.assertEqual(decode_instruction(bytes.fromhex(expected)),
                                 instruction)

    def test_signed_constants_and_addresses(self):
        """Round-trip signed endpoints and the largest encoded address."""
        commands = [Instruction(Opcode.LOAD_CONST, value)
                    for value in (CONSTANT_MIN, -1, 0, CONSTANT_MAX)]
        commands += [Instruction(Opcode.READ, ADDRESS_SPACE - 1)]
        for instruction in commands:
            self.assertEqual(decode_instruction(encode_instruction(
                instruction
            )), instruction)
        self.assertEqual(encode_instruction(Instruction(Opcode.LOAD_CONST, -1)),
                         bytes.fromhex("F1 FF FF 1F 00"))

    def test_invalid_commands(self):
        """Reject incomplete commands, unknown opcodes and reserved bits."""
        cases = [b"", b"\xf1", b"\x00" * INSTRUCTION_BYTES,
                 bytes.fromhex("DA 01 00 00 00"),
                 bytes.fromhex("F1 00 00 20 00"),
                 bytes.fromhex("AD 00 00 00 08")]
        for data in cases:
            with self.subTest(data=data), self.assertRaises(UVMError):
                decode_instruction(data)
        with self.assertRaises(UVMError):
            encode_program([])
