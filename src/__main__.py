"""Командный интерфейс."""

import argparse
import configparser
from pathlib import Path

from .config import read


def run(settings):
    for key, value in vars(settings).items():
        print(f"{key}={value}")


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
