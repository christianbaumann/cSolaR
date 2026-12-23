"""The website for the browser tests: a copy of web/ with the test database, until terminated."""

import signal
import sys
import tempfile
from pathlib import Path

from tests.python.website import Website


def main(port):
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    with tempfile.TemporaryDirectory() as directory:
        website = Website(Path(directory), port)
        website.set_token("unused")
        try:
            website.server.wait()
        finally:
            website.stop()


if __name__ == "__main__":
    main(int(sys.argv[1]))
