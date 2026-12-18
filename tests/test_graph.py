"""Проверки обхода с циклами, фильтрацией и ограничением глубины."""

import unittest
from pathlib import Path

from src.config import read
from src.graph import analyze, bfs


def example(name):
    return analyze(read(Path(f"examples/{name}.ini")))


class GraphTests(unittest.TestCase):
    def test_cycle(self):
        graph = example("test")
        self.assertEqual(list(graph), list("ABCDE"))
        self.assertEqual(graph["D"], ["A"])
        self.assertEqual(graph["C"], ["D", "E"])

    def test_depth(self):
        self.assertEqual(example("depth"), {"A": ["B", "C"], "B": [], "C": []})
        self.assertEqual(bfs("A", None, 0), {"A": []})

    def test_filter(self):
        self.assertEqual(list(example("filter")), list("ABD"))
        self.assertEqual(example("leaf"), {"Z": []})

    def test_long_chain(self):
        def next_node(n):
            return [str(int(n) + 1)]

        self.assertEqual(len(bfs("0", next_node, 2000)), 2001)
