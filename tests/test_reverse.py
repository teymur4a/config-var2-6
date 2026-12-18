"""Прямые и косвенные потребители."""

import unittest
from pathlib import Path

from src.config import read
from src.reverse import reverse


class ReverseTests(unittest.TestCase):
    def test_examples(self):
        for name, expected in (("D", "DBCAFG"), ("E", "EC"), ("Z", "Z")):
            config = read(Path(f"examples/reverse-{name}.ini"))
            self.assertTrue(config.reverse)
            self.assertEqual(list(reverse(config)), list(expected))
