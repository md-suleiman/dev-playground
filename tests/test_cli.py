"""Exercise the public CLI contracts and include both modules' doctests."""
import doctest
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import file_digest
import jsonl_check


ROOT = Path(__file__).resolve().parents[1]


def run_tool(script, *args, data=b""):
    return subprocess.run(
        [sys.executable, str(ROOT / script), *args],
        input=data, capture_output=True, timeout=10, check=False,
    )


class JsonLinesTests(unittest.TestCase):
    def test_file_containing_large_numbers_and_crlf(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "sample log.jsonl")
            path.write_bytes(b'{"id":' + b"7" * 5000 + b'}\r\n-1.25e+2000')
            result = run_tool("jsonl_check.py", str(path))
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"", b""))

    def test_stdin_reports_all_bad_lines_in_order(self):
        data = b'null\n\n"\xff"\n01\nNaN\n[]'
        result = run_tool("jsonl_check.py", "-", data=data)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(
            [line.split(b":", 2)[:2] for line in result.stderr.splitlines()],
            [[b"<stdin>", str(n).encode()] for n in (2, 3, 4, 5)],
        )

    def test_implicit_stdin_and_empty_input(self):
        for data in (b"", b'{"a": 1}\nfalse'):
            with self.subTest(data=data):
                result = run_tool("jsonl_check.py", data=data)
                self.assertEqual((result.returncode, result.stderr), (0, b""))

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_tool("jsonl_check.py", str(Path(directory, "missing")))
        self.assertEqual(result.returncode, 2)
        self.assertTrue(result.stderr)


class FileDigestTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name, "binary artifact")

    def test_empty_file(self):
        self.path.write_bytes(b"")
        result = run_tool("file_digest.py", str(self.path))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.decode().strip(), hashlib.sha256(b"").hexdigest())

    def test_verifies_multichunk_binary_with_uppercase_digest(self):
        data = bytes(range(256)) * 4097
        self.path.write_bytes(data)
        expected = hashlib.sha256(data).hexdigest()
        result = run_tool("file_digest.py", str(self.path), "--expect", expected.upper())
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.decode().strip(), expected)
        self.assertEqual(result.stderr, b"")

    def test_mismatch_still_prints_computed_digest(self):
        self.path.write_bytes(b"abc")
        result = run_tool("file_digest.py", str(self.path), "--expect", "0" * 64)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.decode().strip(), hashlib.sha256(b"abc").hexdigest())
        self.assertIn(b"mismatch", result.stderr)

    def test_invalid_digest_and_missing_file(self):
        for args in ((str(self.path), "--expect", "xyz"), (str(self.path),)):
            with self.subTest(args=args):
                result = run_tool("file_digest.py", *args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertTrue(result.stderr)


def load_tests(loader, tests, pattern):
    tests.addTests(doctest.DocTestSuite(jsonl_check))
    tests.addTests(doctest.DocTestSuite(file_digest))
    return tests
