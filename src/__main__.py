"""Командный интерфейс."""

import argparse
import configparser
from pathlib import Path

from .config import read
from .graph import analyze
from .reverse import reverse


def run(settings):
    graph = reverse(settings) if settings.reverse else analyze(settings)
    for node, targets in graph.items():
        print(node, "->", ", ".join(targets) or "-")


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
