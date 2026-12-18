"""Чтение графа и нерекурсивный обход в ширину."""

import re
from collections import deque
from pathlib import Path

from .config import LETTER
from .maven import Maven


def read_graph(path):
    graph = {}
    lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    for number, line in enumerate(lines, 1):
        line = line.partition("#")[0].strip()
        if not line:
            continue
        name, sep, tail = line.partition(":")
        name = name.strip()
        targets = tail.split()
        if not sep or name in graph:
            raise ValueError(f"строка {number}: нет ':' или повтор узла")
        if not all(re.fullmatch(LETTER, s) for s in [name, *targets]):
            raise ValueError(f"строка {number}: допустимы только A–Z")
        graph[name] = list(dict.fromkeys(targets))
    for targets in list(graph.values()):
        for target in targets:
            graph.setdefault(target, [])
    return graph


def bfs(root, neighbors, limit, exclude=""):
    """Регистрирует узел при постановке в очередь, сохраняет все дуги."""
    graph = {root: []}
    queue = deque([(root, 0)])
    while queue:
        node, depth = queue.popleft()
        if depth >= limit:
            continue
        for child in neighbors(node):
            name = child.split(":")[-2] if ":" in child else child
            if exclude and exclude in name:
                continue
            if child not in graph[node]:
                graph[node].append(child)
            if child not in graph:
                graph[child] = []
                queue.append((child, depth + 1))
    return graph


def analyze(settings):
    if settings.test_mode:
        graph = read_graph(settings.repository)
        if settings.package not in graph:
            raise ValueError("package: узел отсутствует в графе")
        neighbors = graph.__getitem__
    else:
        repo = Maven(settings.repository)

        def neighbors(node):
            return [d.gav for d in repo.direct(node, runtime=True)]

    return bfs(settings.package, neighbors, settings.max_depth,
               settings.exclude)
