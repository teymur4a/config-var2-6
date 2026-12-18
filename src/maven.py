"""Загрузка POM по HTTP и разбор XML без менеджеров пакетов."""

import re
from dataclasses import dataclass
from functools import lru_cache
from http.client import HTTPException
from urllib.request import urlopen
from xml.etree import ElementTree as ET

from .config import GAV

TIMEOUT = 15
MAX_POM = 8 * 1024 * 1024
MAX_PARENTS = 32


def fetch(url):
    try:
        with urlopen(url, timeout=TIMEOUT) as response:
            data = response.read(MAX_POM + 1)
        if len(data) > MAX_POM or b"<!DOCTYPE" in data.upper():
            raise ValueError("недопустимый размер или DOCTYPE")
        root = ET.fromstring(data)
    except (OSError, HTTPException, ET.ParseError, LookupError) as exc:
        raise ValueError(f"{url}: {exc}") from exc
    for element in root.iter():
        element.tag = element.tag.split("}")[-1]
    if root.tag != "project":
        raise ValueError(f"{url}: ожидался project")
    return root


def expand(text, props):
    """Раскрывает вложенные ссылки на свойства POM."""
    seen = set()
    while "${" in text:
        if text in seen or len(seen) > len(props):
            raise ValueError(f"цикл свойств: {text}")
        seen.add(text)
        match = re.search(r"\$\{([^}]+)\}", text)
        if not match or match[1] not in props:
            raise ValueError(f"неизвестное свойство: {text}")
        text = text.replace(match[0], props[match[1]])
    return text


def field(node, key, props, default=""):
    return expand(node.findtext(key, default).strip(), props)


def key_of(node, props):
    group = field(node, "groupId", props)
    artifact = field(node, "artifactId", props)
    return f"{group}:{artifact}"


@dataclass(frozen=True)
class Dependency:
    gav: str
    scope: str
    optional: bool


def dependency(node, props, managed, strict):
    key = key_of(node, props)
    version = field(node, "version", props)
    if not version:
        version = expand(managed.get(key, ""), props)
    if not version and not strict:
        version = "managed"
    gav = f"{key}:{version}"
    if not re.fullmatch(GAV, gav):
        raise ValueError(f"нужна фиксированная версия для {gav}")
    return Dependency(gav, field(node, "scope", props, "compile"),
                      field(node, "optional", props) == "true")


class Maven:
    """Читает координаты, наследование, свойства и управляемые версии."""

    def __init__(self, base):
        self.base = base

    @lru_cache(maxsize=512)
    def pom(self, gav):
        if not re.fullmatch(GAV, gav):
            raise ValueError(f"некорректные координаты {gav}")
        group, name, version = gav.split(":")
        path = f"{group.replace('.', '/')}/{name}/{version}"
        return fetch(f"{self.base}/{path}/{name}-{version}.pom")

    def lineage(self, gav):
        chain = {}
        while gav:
            if gav in chain or len(chain) >= MAX_PARENTS:
                raise ValueError("цикл или слишком длинная цепочка parent")
            root = chain[gav] = self.pom(gav)
            parent = root.find("parent")
            if parent is None:
                break
            gav = key_of(parent, {}) + ":" + field(parent, "version", {})
        return reversed(chain.items())

    def model(self, gav):
        props, managed, entries = {}, {}, {}
        for coord, root in self.lineage(gav):
            group, name, version = coord.split(":")
            props.update({e.tag: (e.text or "").strip()
                          for e in root.findall("properties/*")})
            for prefix in ("project.", "pom."):
                props[prefix + "version"] = version
                props[prefix + "groupId"] = group
                props[prefix + "artifactId"] = name
            for node in root.findall("dependencyManagement/dependencies/*"):
                if node.findtext("scope") != "import":
                    managed[key_of(node, props)] = node.findtext("version", "")
            for node in root.findall("dependencies/dependency"):
                entries[key_of(node, props)] = node
            if root.find("parent") is not None:
                parent_version = root.findtext("parent/version")
                props["project.parent.version"] = parent_version
        return props, managed, entries.values()

    def direct(self, gav, runtime=False):
        props, managed, entries = self.model(gav)
        result = []
        for node in entries:
            scope = field(node, "scope", props, "compile")
            if runtime and scope not in ("compile", "runtime"):
                continue
            if runtime and field(node, "optional", props) == "true":
                continue
            result.append(dependency(node, props, managed, runtime))
        return result
