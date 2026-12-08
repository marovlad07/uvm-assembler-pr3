"""Validate file destinations to preserve the input program."""

from pathlib import Path

from .errors import UVMError


def distinct_paths(source, destination):
    """Reject identical paths, symlinks and hard links to the input file."""
    source, destination = Path(source), Path(destination)
    same = source.resolve() == destination.resolve()
    if destination.exists():
        same = same or source.samefile(destination)
    if same:
        raise UVMError("Входной и выходной файлы должны различаться")


def write_binary(filename, data):
    """Create the destination directory and save encoded machine code."""
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
