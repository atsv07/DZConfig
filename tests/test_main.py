import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import main


class TestCli(unittest.TestCase):
    def _run_main(self, text, output_path):
        with mock.patch("sys.stdin", io.StringIO(text)):
            return main(["-o", output_path])

    def test_writes_yaml(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.yaml")
            code = self._run_main("(def MSG 'привет') (def N ^{5 1 +})", path)
            self.assertEqual(code, 0)
            content = Path(path).read_text(encoding="utf-8")
        self.assertIn("MSG: привет", content)
        self.assertIn("N: 6", content)

    def test_error_exit_code_and_no_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.yaml")
            code = self._run_main("(def A 007)", path)
            self.assertEqual(code, 1)
            self.assertFalse(os.path.exists(path))

    def test_empty_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.yaml")
            code = self._run_main("", path)
            self.assertEqual(code, 0)
            self.assertEqual(Path(path).read_text(encoding="utf-8"), "{}\n")

    def test_unwritable_output(self):
        code = self._run_main("(def A 1)", "/nonexistent_dir_xyz/out.yaml")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()