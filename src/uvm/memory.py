"""Provide one sparse byte-addressable memory for instructions and data."""

from .errors import UVMError
from .spec import ADDRESS_SPACE, INSTRUCTION_BYTES, WORD_MAX, WORD_MIN, ZERO

WORD_BYTES = INSTRUCTION_BYTES


def checked_span(address, size):
    """Validate a byte interval without allocating the whole address space."""
    if type(address) is not int or type(size) is not int:
        raise UVMError("Адрес и размер должны быть целыми числами")
    if size < ZERO or not ZERO <= address <= ADDRESS_SPACE - size:
        raise UVMError("Обращение за пределы памяти УВМ")


class Memory:
    """Store allocated bytes in a single dictionary; absent bytes are zero."""

    def __init__(self):
        """Initialize shared storage for machine code and signed words."""
        self.storage = {}

    def write_bytes(self, address, data):
        """Write bytes, permitting self-modification of loaded instructions."""
        checked_span(address, len(data))
        for offset, value in enumerate(data):
            self.storage[address + offset] = value

    def read_bytes(self, address, size):
        """Read an interval with zero-filled uninitialized bytes."""
        checked_span(address, size)
        return bytes(self.storage.get(address + offset, 0)
                     for offset in range(size))

    def read_word(self, address):
        """Read a little-endian signed 40-bit data word at a byte address."""
        return int.from_bytes(self.read_bytes(address, WORD_BYTES),
                              "little", signed=True)

    def write_word(self, address, value):
        """Validate and write a signed 40-bit word into the shared memory."""
        if type(value) is not int or not WORD_MIN <= value <= WORD_MAX:
            raise UVMError("Значение не помещается в знаковое слово 40 бит")
        data = value.to_bytes(WORD_BYTES, "little", signed=True)
        self.write_bytes(address, data)
