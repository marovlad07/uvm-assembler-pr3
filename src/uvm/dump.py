"""Validate dump ranges and export actual shared-memory words to CSV."""

import csv
from pathlib import Path

from .errors import UVMError
from .memory import WORD_BYTES, checked_span
from .spec import ZERO

MAX_DUMP_WORDS = 100000


def parse_range(text):
    """Parse START:STOP with decimal/hex byte addresses and exclusive STOP."""
    try:
        start_text, stop_text = text.split(":")
        start, stop = int(start_text, 0), int(stop_text, 0)
    except ValueError as error:
        raise UVMError("Диапазон должен иметь формат START:STOP") from error
    if stop <= start:
        raise UVMError("Конец диапазона должен быть больше начала")
    checked_span(start, stop - start)
    if (stop - start) % WORD_BYTES:
        raise UVMError("Длина диапазона должна быть кратна 5 байтам")
    if (stop - start) // WORD_BYTES > MAX_DUMP_WORDS:
        raise UVMError(f"Дамп не должен превышать {MAX_DUMP_WORDS} слов")
    return start, stop


def write_dump(memory, filename, start, stop):
    """Export each word's byte address, signed value and exact raw bytes."""
    parse_range(f"{start}:{stop}")
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["address", "value", "bytes"])
        for address in range(start, stop, WORD_BYTES):
            data = memory.read_bytes(address, WORD_BYTES)
            writer.writerow([address, memory.read_word(address),
                             data.hex(" ").upper()])
