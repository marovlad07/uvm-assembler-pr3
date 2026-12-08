"""Exercise the CLI against real temporary source and binary files."""

import contextlib
import csv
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
            source = PROJECT / "examples/specification.json"
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                status = main(["assemble", "--input", str(source),
                               "--output", str(output), "--test"])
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

    def test_interpret_cli(self):
        """Both CLI commands persist the expected in-place vector result."""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "vector.bin"
            dump = Path(folder) / "vector.csv"
            source = PROJECT / "examples/vector_mixed.json"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["assemble", "--input", str(source),
                                       "--output", str(binary)]), 0)
                self.assertEqual(main(["interpret", "--input", str(binary),
                                       "--dump", str(dump),
                                       "--range", "512:542"]), 0)
            with dump.open(encoding="utf-8", newline="") as stream:
                values = [int(row["value"]) for row in csv.DictReader(stream)]
            self.assertEqual(values, [3, 0, 5, 8, 2, 1])

    def test_invalid_cli_arguments(self):
        """Bad files, ranges and missing required options fail cleanly."""
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "broken.bin"
            bad.write_bytes(b"\xf1")
            cases = [
                ["interpret", "--input", str(bad), "--dump",
                 str(Path(folder) / "dump.csv"), "--range", "512:542"],
                ["interpret", "--input", str(bad), "--dump",
                 str(Path(folder) / "dump.csv"), "--range", "wrong"],
                ["assemble", "--input", "missing-file.json", "--output",
                 str(Path(folder) / "missing.bin")],
            ]
            for arguments in cases:
                with self.subTest(args=arguments):
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(main(arguments), 2)
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                main(["assemble"])
        self.assertEqual(caught.exception.code, 2)
