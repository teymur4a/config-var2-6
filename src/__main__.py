"""Командный интерфейс."""

import argparse
import configparser
from pathlib import Path

from .config import read
from .maven import Maven


def run(settings):
    if settings.test_mode:
        raise ValueError("На этапе 2 нужен URL Maven, выберите core.ini")
    deps = Maven(settings.repository).direct(settings.package)
    for dep in deps:
        print(dep.gav, dep.scope, "optional" if dep.optional else "")
    if not deps:
        print("Нет прямых зависимостей")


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
