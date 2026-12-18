"""Чтение параметров с явной проверкой форматов."""

import configparser
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

LETTER = r"[A-Z]"
PART = r"[A-Za-z0-9_][A-Za-z0-9_.+-]*"
GAV = ":".join([PART] * 3)
KEYS = "package repository test_mode output ascii_tree max_depth exclude"


def flag(section, key):
    value = section[key].lower()
    if value not in ("true", "false"):
        raise ValueError(f"{key}: ожидается true или false")
    return value == "true"


def source(base, value, test):
    if test:
        path = base / value
        if not path.is_file():
            raise ValueError(f"repository: нет файла {path}")
        return str(path)
    url = urlsplit(value)
    if url.scheme not in ("http", "https") or not url.hostname:
        raise ValueError("repository: нужен URL HTTP(S)")
    if url.query or url.fragment or url.username or " " in value:
        raise ValueError("repository: некорректный адрес")
    if url.port == 0:
        raise ValueError("repository: неверный порт")
    return value.rstrip("/")


def validate(section, base):
    missing = set(KEYS.split()) - set(section)
    extra = set(section) - set(KEYS.split()) - {"reverse", "candidates"}
    if missing or extra:
        absent = sorted(missing)
        raise ValueError(f"Отсутствуют {absent}, лишние {sorted(extra)}")
    output = base / section["output"]
    if output.suffix.lower() != ".svg" or output.is_dir():
        raise ValueError("output: укажите имя файла .svg")
    if any(p.is_file() for p in output.parents):
        raise ValueError("output: родитель должен быть каталогом")
    if not section["max_depth"].isdecimal():
        raise ValueError("max_depth: требуется целое число от нуля")
    if not re.fullmatch(r"[\w.+:-]*", section["exclude"]):
        raise ValueError("exclude: недопустимый символ в подстроке")


@dataclass(frozen=True)
class Settings:
    """Пути вычисляются относительно расположения INI."""

    package: str
    repository: str
    test_mode: bool
    output: Path
    ascii_tree: bool
    max_depth: int
    exclude: str
    reverse: bool = False
    candidates: str = ""


def read(path):
    parser = configparser.ConfigParser(interpolation=None)
    with path.open(encoding="utf-8-sig") as file:
        parser.read_file(file)
    if parser.sections() != ["graph"]:
        raise ValueError("Требуется секция [graph]")
    data = parser["graph"]
    base = path.resolve().parent
    validate(data, base)
    test = flag(data, "test_mode")
    if not re.fullmatch(LETTER if test else GAV, data["package"]):
        raise ValueError("package: нужна буква A–Z или group:artifact:version")
    return Settings(
        data["package"], source(base, data["repository"], test), test,
        base / data["output"], flag(data, "ascii_tree"),
        int(data["max_depth"]), data["exclude"],
        flag(data, "reverse") if "reverse" in data else False,
        data.get("candidates", ""),
    )
