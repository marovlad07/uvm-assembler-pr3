"""Interpret commands fetched from shared code/data memory."""

from .codec import MAX_BINARY_BYTES, decode_instruction
from .errors import UVMError
from .memory import Memory
from .spec import INSTRUCTION_BYTES, Opcode


class Machine:
    """Execute a fixed-length program until the PC reaches its original end."""

    def __init__(self, program):
        """Load code at byte address zero in the same memory used by data."""
        if not program or len(program) % INSTRUCTION_BYTES:
            raise UVMError("Размер программы должен быть ненулевым и кратным 5")
        if len(program) > MAX_BINARY_BYTES:
            raise UVMError("Превышен максимальный размер программы")
        self.memory = Memory()
        self.memory.write_bytes(0, program)
        self.program_size = len(program)
        self.pc = 0
        self.accumulator = 0
        self.steps = 0

    def execute(self, instruction):
        """Apply an instruction, including abs through the accumulator pointer."""
        if instruction.opcode == Opcode.LOAD_CONST:
            self.accumulator = instruction.operand
        elif instruction.opcode == Opcode.READ:
            self.accumulator = self.memory.read_word(instruction.operand)
        elif instruction.opcode == Opcode.WRITE:
            self.memory.write_word(instruction.operand, self.accumulator)
        elif instruction.opcode == Opcode.ABS:
            self.accumulator = abs(self.memory.read_word(self.accumulator))
        else:
            raise UVMError("Неизвестная операция интерпретатора")

    def run(self):
        """Fetch, decode and execute without using a separate immutable code."""
        while self.pc < self.program_size:
            position = self.pc
            try:
                data = self.memory.read_bytes(position, INSTRUCTION_BYTES)
                instruction = decode_instruction(data)
                self.pc += INSTRUCTION_BYTES
                self.execute(instruction)
            except UVMError as error:
                raise UVMError(f"Адрес команды {position}: {error}") from error
            self.steps += 1
        return self
