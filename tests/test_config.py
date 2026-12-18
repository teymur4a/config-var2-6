"""Демонстрация ошибок каждого из семи параметров."""

import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.config import read


class ConfigTests(unittest.TestCase):
    def test_examples(self):
        self.assertTrue(read(Path("examples/test.ini")).test_mode)
        self.assertFalse(read(Path("examples/core.ini")).test_mode)

    def test_invalid(self):
        errors = dict(package="bad", repository="ftp://x", test_mode="?",
                      output="a.png", ascii_tree="?", max_depth="-1",
                      exclude="*")
        template = Path("examples/core.ini").read_text(encoding="utf8")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "bad.ini"
            for key, value in errors.items():
                with self.subTest(key=key):
                    data = re.sub(f"(?m)^{key} =.*", f"{key} = {value}",
                                  template)
                    path.write_text(data, encoding="utf8")
                    with self.assertRaisesRegex(ValueError, key):
                        read(path)
