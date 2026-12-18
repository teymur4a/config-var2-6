"""Формирование DOT, SVG и ASCII-дерева."""

import json
import shutil
import subprocess


def tree(graph):
    """Повторённый узел помечается звёздочкой и не раскрывается дважды."""
    seen = set()
    stack = [(next(iter(graph)), "", "")]
    while stack:
        node, prefix, branch = stack.pop()
        repeated = node in seen
        yield prefix + branch + node + (" [*]" if repeated else "")
        if repeated:
            continue
        seen.add(node)
        if branch:
            prefix += "    " if branch == "`-- " else "|   "
        for index, child in enumerate(reversed(graph[node])):
            stack.append((child, prefix, "|-- " if index else "`-- "))


def dot(graph):
    lines = [
        "digraph dependencies {",
        '  graph [rankdir=LR, bgcolor="#f6f9fc", pad=0.35, nodesep=0.45];',
        '  node [shape=box, style="rounded,filled", fontname="Arial",',
        '        color="#9abac9", fillcolor="white", fontcolor="#123650",',
        '        margin="0.22,0.14"];',
        '  edge [color="#377589", arrowsize=0.75];',
    ]
    root = next(iter(graph))
    for node, targets in graph.items():
        name = json.dumps(node)
        label = json.dumps(node.replace(":", "\n"))
        style = ' fillcolor="#10445a" fontcolor="white"' if node == root else ""
        lines.append(f"  {name} [label={label}{style}];")
        for target in targets:
            lines.append(f"  {name} -> {json.dumps(target)};")
    return "\n".join(lines + ["}", ""])


def save(graph, output):
    """Передаёт DOT локальному Graphviz, не запуская системную оболочку."""
    program = shutil.which("dot")
    if not program:
        raise ValueError("Установите Graphviz и добавьте dot в PATH")
    output.parent.mkdir(parents=True, exist_ok=True)
    source = output.with_suffix(".dot")
    data = dot(graph).encode("utf-8")
    source.write_bytes(data)
    result = subprocess.run(
        [program, "-Tsvg"], input=data, capture_output=True, check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace"))
    output.write_bytes(result.stdout)
