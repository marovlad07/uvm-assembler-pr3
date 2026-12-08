"""Parse the documented JSON assembly language into instructions."""

import json
from pathlib import Path

from .errors import UVMError
from .spec import ARGUMENTS, MAX_INSTRUCTIONS, MNEMONICS, Instruction

MAX_SOURCE_BYTES = 4 * 1024 * 1024


def unique_object(pairs):
    """Reject duplicate JSON object keys instead of silently replacing them."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise UVMError(f"Повторяющийся ключ JSON: {key}")
        result[key] = value
    return result


def parse_command(record):
    """Validate one source command and construct its intermediate form."""
    if not isinstance(record, dict) or not isinstance(record.get("op"), str):
        raise UVMError("Команда должна быть объектом с текстовым полем op")
    if record["op"] not in MNEMONICS:
        raise UVMError(f"Неизвестная команда: {record['op']}")
    opcode = MNEMONICS[record["op"]]
    argument = ARGUMENTS[opcode]
    expected = {"op", argument} if argument else {"op"}
    if set(record) != expected:
        raise UVMError(f"Ожидались поля: {', '.join(sorted(expected))}")
    operand = record[argument] if argument else None
    return Instruction(opcode, operand)


def parse_source(text):
    """Translate a nonempty JSON array to intermediate instructions."""
    try:
        records = json.loads(text, object_pairs_hook=unique_object)
    except ValueError as error:
        raise UVMError(f"Некорректный JSON: {error}") from error
    if not isinstance(records, list) or not records:
        raise UVMError("Программа должна быть непустым массивом команд")
    if len(records) > MAX_INSTRUCTIONS:
        raise UVMError(f"В программе больше {MAX_INSTRUCTIONS} команд")
    instructions = []
    for number, record in enumerate(records, start=1):
        try:
            instructions.append(parse_command(record))
        except UVMError as error:
            raise UVMError(f"Команда {number}: {error}") from error
    return instructions


def read_source(filename):
    """Read a bounded UTF-8 JSON program from disk."""
    path = Path(filename)
    if path.stat().st_size > MAX_SOURCE_BYTES:
        raise UVMError("Исходный JSON превышает 4 МиБ")
    return parse_source(path.read_text(encoding="utf-8-sig"))
