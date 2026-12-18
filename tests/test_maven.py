"""Проверка URL, пространств имён, parent и свойств."""

import unittest
from io import BytesIO
from unittest.mock import patch

from src.maven import Maven, expand

PARENT = b"""<project><properties><rev>2</rev></properties>
<dependencyManagement><dependencies><dependency>
<groupId>g</groupId><artifactId>b</artifactId><version>${rev}</version>
</dependency></dependencies></dependencyManagement></project>"""

CHILD = b"""<project xmlns="http://maven.apache.org/POM/4.0.0">
<parent><groupId>g</groupId><artifactId>p</artifactId><version>1</version>
</parent><dependencies>
<dependency><groupId>g</groupId><artifactId>b</artifactId></dependency>
<dependency><groupId>g</groupId><artifactId>c</artifactId>
<version>${project.version}</version><scope>test</scope></dependency>
</dependencies></project>"""


class MavenTests(unittest.TestCase):
    @patch("src.maven.urlopen")
    def test_pom(self, get):
        get.side_effect = [BytesIO(CHILD), BytesIO(PARENT)]
        repo = Maven("https://example.org")
        deps = repo.direct("a.b:x:3")
        url = get.call_args_list[0].args[0]
        self.assertEqual(url, "https://example.org/a/b/x/3/x-3.pom")
        self.assertEqual([d.gav for d in deps], ["g:b:2", "g:c:3"])
        self.assertEqual(len(repo.direct("a.b:x:3", True)), 1)

    def test_property_cycle(self):
        with self.assertRaises(ValueError):
            expand("${a}", {"a": "${a}"})

    @patch("src.maven.urlopen")
    def test_broken(self, get):
        get.return_value = BytesIO(b"<broken>")
        with self.assertRaises(ValueError):
            Maven("https://example.org").direct("a:b:1")
