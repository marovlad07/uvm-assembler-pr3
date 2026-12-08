"""Encode and decode the variant's fixed-width little-endian commands."""

from pathlib import Path

from .errors import UVMError
from .spec import (
    ADDRESS_BITS, CONSTANT_BITS, INSTRUCTION_BYTES, MAX_INSTRUCTIONS,
    OPCODE_BITS, Instruction, Opcode,
)

MAX_BINARY_BYTES = MAX_INSTRUCTIONS * INSTRUCTION_BYTES
OPCODE_MASK = (1 << OPCODE_BITS) - 1
CONSTANT_MASK = (1 << CONSTANT_BITS) - 1
CONSTANT_SIGN_BIT = 1 << (CONSTANT_BITS - 1)


def encode_instruction(instruction):
    """Place opcode in bits 0–7 and operand above it; clear reserved bits."""
    fields = instruction.fields()
    word = fields["A"] | (fields.get("B", 0) << OPCODE_BITS)
    return word.to_bytes(INSTRUCTION_BYTES, "little")


def decode_instruction(data):
    """Decode one command, rejecting unknown codes and nonzero padding."""
    if len(data) != INSTRUCTION_BYTES:
        raise UVMError("Команда должна занимать ровно 5 байт")
    word = int.from_bytes(data, "little")
    try:
        opcode = Opcode(word & OPCODE_MASK)
    except ValueError as error:
        raise UVMError("Неизвестный машинный код операции") from error
    bits = ADDRESS_BITS if opcode in (Opcode.READ, Opcode.WRITE) else 0
    if opcode == Opcode.LOAD_CONST:
        bits = CONSTANT_BITS
    if word >> (OPCODE_BITS + bits):
        raise UVMError("Ненулевые резервные биты команды")
    if opcode == Opcode.ABS:
        return Instruction(opcode)
    operand = word >> OPCODE_BITS
    if opcode == Opcode.LOAD_CONST and operand & CONSTANT_SIGN_BIT:
        operand -= 1 << CONSTANT_BITS
    return Instruction(opcode, operand)


def encode_program(instructions):
    """Combine validated instructions into a bounded binary program."""
    if not instructions or len(instructions) > MAX_INSTRUCTIONS:
        raise UVMError("Недопустимое количество команд")
    return b"".join(encode_instruction(item) for item in instructions)


def read_binary(filename):
    """Read a bounded binary file with a whole number of commands."""
    path = Path(filename)
    if path.stat().st_size > MAX_BINARY_BYTES:
        raise UVMError("Двоичная программа превышает лимит команд")
    data = path.read_bytes()
    if not data or len(data) % INSTRUCTION_BYTES:
        raise UVMError("Размер программы должен быть ненулевым и кратным 5")
    return data


def hexadecimal(data):
    """Format bytes exactly like the examples in the specification."""
    return ", ".join(f"0x{value:02X}" for value in data)
