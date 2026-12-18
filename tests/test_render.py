"""Сквозные проверки на локальном HTTP-репозитории."""

import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from src.config import read
from src.demo import NAMES, local_repo
from src.graph import analyze
from src.render import dot, save, tree


class RenderTests(unittest.TestCase):
    def test_cycle(self):
        graph = {"A": ["B", "C"], "B": ["A"], "C": []}
        self.assertEqual(list(tree(graph)), [
            "A", "|-- B", "|   `-- A [*]", "`-- C",
        ])
        self.assertIn('"B" -> "A"', dot(graph))

    def test_http_svg(self):
        with local_repo() as url, TemporaryDirectory() as folder:
            for name in NAMES:
                config = read(Path(f"examples/{name}.ini"))
                graph = analyze(replace(config, repository=url))
                expected = 1 if name == "core" else 3
                self.assertEqual(sum(map(len, graph.values())), expected)
                path = Path(folder) / f"{name}.svg"
                save(graph, path)
                root = ET.parse(path).getroot()
                self.assertTrue(root.tag.endswith("}svg"))
                edges = root.findall(".//*[@class='edge']")
                self.assertEqual(len(edges), expected)
                self.assertTrue(path.with_suffix(".dot").exists())

    def test_unicode_path(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Рабочий стол" / "граф 6.svg"
            save({"A": ["B"], "B": []}, path)
            self.assertTrue(ET.parse(path).getroot().tag.endswith("}svg"))
            self.assertTrue(path.with_suffix(".dot").exists())
