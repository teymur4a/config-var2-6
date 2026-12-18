"""Воспроизводимый запуск на сокращённых учебных POM через HTTP."""

from contextlib import contextmanager
from dataclasses import replace
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from .config import read
from .graph import analyze
from .render import save, tree

NAMES = ("core", "javax", "jakarta-servlet6")


@contextmanager
def local_repo():
    handler = partial(SimpleHTTPRequestHandler, directory="examples/repository")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def main():
    with local_repo() as url:
        for name in NAMES:
            config = read(Path(f"examples/{name}.ini"))
            graph = analyze(replace(config, repository=url))
            save(graph, config.output)
            text = "\n".join(tree(graph)) + "\n"
            config.output.with_suffix(".txt").write_text(text, encoding="utf8")
            print(text)


if __name__ == "__main__":
    main()
