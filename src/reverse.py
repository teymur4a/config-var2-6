"""Поиск потребителей пакета в ограниченном наборе пакетов."""

from .graph import bfs, read_graph
from .maven import Maven


def invert(graph):
    result = {name: [] for name in graph}
    for node, targets in graph.items():
        for target in targets:
            result.setdefault(target, []).append(node)
    return result


def reverse(settings):
    """Для Maven нужен список кандидатов, так как POM даёт исходящие дуги."""
    if settings.test_mode:
        graph = read_graph(settings.repository)
    else:
        if not settings.candidates:
            raise ValueError("укажите candidates в INI для обратного поиска")
        repo = Maven(settings.repository)
        graph = {settings.package: []}
        for node in settings.candidates.split():
            graph[node] = [d.gav for d in repo.direct(node, runtime=True)]
    index = invert(graph)
    if settings.package not in index:
        raise ValueError("нет пакета в тестовом графе")
    return bfs(settings.package, index.__getitem__, settings.max_depth,
               settings.exclude)
