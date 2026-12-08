"""Describe the four instructions and their exact bit-field widths."""

from dataclasses import dataclass
from enum import IntEnum

from .errors import UVMError

INSTRUCTION_BYTES = 5
OPCODE_BITS = 8
CONSTANT_BITS = 21
ADDRESS_BITS = 27
WORD_BITS = INSTRUCTION_BYTES * OPCODE_BITS
ADDRESS_SPACE = 1 << ADDRESS_BITS
CONSTANT_MIN = -(1 << (CONSTANT_BITS - 1))
CONSTANT_MAX = (1 << (CONSTANT_BITS - 1)) - 1
WORD_MIN = -(1 << (WORD_BITS - 1))
WORD_MAX = (1 << (WORD_BITS - 1)) - 1
ZERO = 0
MAX_INSTRUCTIONS = 10000


class Opcode(IntEnum):
    """Use exactly the operation codes printed in the assignment."""

    LOAD_CONST = 241
    READ = 173
    WRITE = 116
    ABS = 218


MNEMONICS = {
    "load_const": Opcode.LOAD_CONST,
    "read": Opcode.READ,
    "write": Opcode.WRITE,
    "abs": Opcode.ABS,
}
ARGUMENTS = {
    Opcode.LOAD_CONST: "value", Opcode.READ: "address",
    Opcode.WRITE: "address", Opcode.ABS: None,
}


@dataclass(frozen=True)
class Instruction:
    """Store a decoded instruction with a signed semantic constant."""

    opcode: Opcode
    operand: int | None = None

    def __post_init__(self):
        """Enforce field types and bounds for every construction path."""
        if not isinstance(self.opcode, Opcode):
            raise UVMError("Неизвестный код операции")
        if self.opcode == Opcode.ABS:
            if self.operand is not None:
                raise UVMError("abs не принимает операндов")
            return
        if type(self.operand) is not int:
            raise UVMError("Операнд должен быть целым числом, не bool")
        if self.opcode == Opcode.LOAD_CONST:
            if not CONSTANT_MIN <= self.operand <= CONSTANT_MAX:
                raise UVMError("Константа не помещается в знаковое поле 21 бит")
        elif not ZERO <= self.operand < ADDRESS_SPACE:
            raise UVMError("Адрес не помещается в беззнаковое поле 27 бит")

    def fields(self):
        """Return the specification's unsigned physical A/B fields."""
        result = {"A": int(self.opcode)}
        if self.operand is not None:
            mask = (1 << CONSTANT_BITS) - 1
            result["B"] = (self.operand & mask
                           if self.opcode == Opcode.LOAD_CONST
                           else self.operand)
        return result
