"""A fake web host: an FTP server with explicit TLS that records what it receives."""

import subprocess
import threading

from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler, TLS_DTPHandler, TLS_FTPHandler
from pyftpdlib.ioloop import IOLoop
from pyftpdlib.servers import FTPServer

USER = "publisher"
PASSWORD = "ftp-secret-2026"
TIMEOUT = 10


def certificate(directory):
    """A self-signed certificate for 127.0.0.1, with its key in the same file."""
    pem, key = directory / "host.pem", directory / "host.key"
    command = "openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj /CN=127.0.0.1"
    extensions = ["-addext", "subjectAltName=IP:127.0.0.1"]
    files = ["-keyout", str(key), "-out", str(pem)]
    subprocess.run(
        command.split() + extensions + files, check=True, capture_output=True, timeout=TIMEOUT
    )
    both = directory / "both.pem"
    both.write_text(key.read_text() + pem.read_text())
    return pem, both


class DataChannel(TLS_DTPHandler):
    """Never writes zero bytes.

    pyftpdlib does so for an empty listing. During the TLS handshake it takes the failure for a
    disconnect and closes without the TLS goodbye, which curl with OpenSSL 3 reports as error 56.
    """

    def send(self, data):
        return super().send(data) if data else 0


class Recording:
    """Mixed into an FTP handler: keeps the commands and refuses to store one file."""

    def pre_process_command(self, line, cmd, arg):
        self.commands.append(cmd)
        super().pre_process_command(line, cmd, arg)

    def ftp_STOR(self, file, mode="w"):
        if self.rejected and file.endswith(self.rejected):
            self.respond("550 Disk full.")
            return None
        return super().ftp_STOR(file, mode)


def handler(root, keyfile):
    authorizer = DummyAuthorizer()
    authorizer.add_user(USER, PASSWORD, str(root), perm="elradfmwMT")
    base = TLS_FTPHandler if keyfile else FTPHandler
    attributes = {"authorizer": authorizer, "commands": [], "rejected": None}
    if keyfile:
        attributes |= {"certfile": str(keyfile), "dtp_handler": DataChannel}
    return type("Handler", (Recording, base), attributes)


class Host:
    def __init__(self, root, keyfile=None):
        self.root = root
        self.handler = handler(root, keyfile)
        self.server = FTPServer(("127.0.0.1", 0), self.handler, ioloop=IOLoop())
        self.address = f"127.0.0.1:{self.server.address[1]}"
        self.running = True
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()

    def serve(self):
        while self.running:
            self.server.serve_forever(timeout=0.05, blocking=False, handle_exit=False)

    def files(self):
        found = (path for path in self.root.rglob("*") if path.is_file())
        return {str(path.relative_to(self.root)): path.read_bytes() for path in found}

    def stop(self):
        self.running = False
        self.thread.join(TIMEOUT)
        self.server.close_all()
