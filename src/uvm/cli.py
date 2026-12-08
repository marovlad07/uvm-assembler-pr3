"""Expose the assembler's stage-one command-line interface."""

import argparse
import json
import sys

from .assembler import read_source
from .codec import encode_instruction, encode_program, hexadecimal, read_binary
from .dump import parse_range, write_dump
from .errors import UVMError
from .files import distinct_paths, write_binary
from .machine import Machine


def parser():
    """Define required file paths and the assembler test-mode flag."""
    root = argparse.ArgumentParser(description="УВМ, ПР №3, вариант 14")
    commands = root.add_subparsers(dest="command", required=True)
    assemble = commands.add_parser("assemble", help="Ассемблировать JSON")
    assemble.add_argument("--input", required=True, help="Исходный JSON")
    assemble.add_argument("--output", required=True, help="Двоичный результат")
    assemble.add_argument("--test", action="store_true", help="Поля и байты")
    interpret = commands.add_parser("interpret", help="Исполнить бинарный код")
    interpret.add_argument("--input", required=True, help="Бинарная программа")
    interpret.add_argument("--dump", required=True, help="Дамп памяти CSV")
    interpret.add_argument("--range", required=True, dest="address_range",
                           help="START:STOP, STOP не включен, шаг 5 байт")
    return root


def assemble_program(args):
    """Assemble JSON and optionally print physical fields and output bytes."""
    distinct_paths(args.input, args.output)
    instructions = read_source(args.input)
    data = encode_program(instructions)
    write_binary(args.output, data)
    if args.test:
        for number, instruction in enumerate(instructions, start=1):
            fields = json.dumps(instruction.fields(), ensure_ascii=False)
            encoded = hexadecimal(encode_instruction(instruction))
            print(f"{number}: {fields} | {encoded}")
    print(f"Ассемблировано команд: {len(instructions)}")
    print(f"Записано байт: {len(data)}")


def main(argv=None):
    """Dispatch CLI operations and give predictable process exit codes."""
    args = parser().parse_args(argv)
    try:
        if args.command == "assemble":
            assemble_program(args)
        else:
            interpret_program(args)
    except (UVMError, OSError, UnicodeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2
    return 0


def interpret_program(args):
    """Execute shared-memory code and save the selected memory range."""
    distinct_paths(args.input, args.dump)
    start, stop = parse_range(args.address_range)
    machine = Machine(read_binary(args.input)).run()
    write_dump(machine.memory, args.dump, start, stop)
    print(f"Выполнено команд: {machine.steps}")
    print(f"Аккумулятор: {machine.accumulator}")
    print(f"Дамп памяти: {args.dump}, диапазон [{start}, {stop})")
