"""Командный интерфейс."""

import argparse
import configparser
from pathlib import Path

from .config import read
from .graph import analyze
from .render import save, tree


def run(settings):
    graph = analyze(settings)
    if settings.ascii_tree:
        print("\n".join(tree(graph)))
    save(graph, settings.output)
    print("DOT:", settings.output.with_suffix(".dot").resolve())
    print("SVG:", settings.output.resolve())


def main():
    parser = argparse.ArgumentParser(description="Граф зависимостей Maven")
    parser.add_argument("config", type=Path, help="Путь к INI")
    args = parser.parse_args()
    try:
        run(read(args.config))
    except (ValueError, OSError, configparser.Error) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
