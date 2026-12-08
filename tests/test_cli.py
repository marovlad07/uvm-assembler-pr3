"""Exercise the CLI against real temporary source and binary files."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from uvm.cli import main

PROJECT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    """Check persisted bytes, diagnostics and input-file preservation."""

    def test_assemble_cli(self):
        """The real CLI produces the complete specification binary."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "result.bin"
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                status = main(["assemble", "--input", str(PROJECT /
                    "examples/specification.json"), "--output", str(output),
                    "--test"])
            self.assertEqual(status, 0)
            self.assertEqual(output.read_bytes(), bytes.fromhex(
                "F1 F4 00 00 00 AD A5 00 00 00 "
                "74 C6 01 00 00 DA 00 00 00 00"
            ))
            self.assertIn("Ассемблировано команд: 4", stream.getvalue())

    def test_preserve_source(self):
        """An output equal to the input fails without modifying the input."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "program.json"
            text = '[{"op":"abs"}]'
            source.write_text(text, encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                status = main(["assemble", "--input", str(source),
                               "--output", str(source)])
            self.assertEqual(status, 2)
            self.assertEqual(source.read_text(encoding="utf-8"), text)
