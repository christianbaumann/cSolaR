"""The published website on Apache in Docker, next to an existing static site."""

import http.client
import shutil
import ssl
import subprocess
import time
import uuid
from pathlib import Path

from tests.python.website import DATABASE, NAME, ROOT

IMAGE = "csolar-hosting"
EXISTING = "<!doctype html><title>Existing website</title>"
# The name the visitor uses; the ports of the container are random.
ADDRESS = "portal.test"
TIMEOUT = 10
BUILD_TIMEOUT = 600
# Tests in a container, as under act, do not reach ports published on the Docker host.
IN_CONTAINER = Path("/.dockerenv").exists()
# Replaces the image's mod_php by php-cgi.
AS_CGI = (
    "a2dismod -f php && a2enmod actions cgi && "
    "cp /etc/apache2/cgi-php.conf /etc/apache2/conf-enabled/ && exec apache2-foreground"
)


def docker(*arguments, timeout=TIMEOUT * 3):
    command = ["docker", *arguments]
    result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=timeout)
    return result.stdout.strip()


def settings():
    # The database of docker-compose.yml, seen from inside a container.
    dsn = f"mysql:host=host.docker.internal;port={DATABASE['port']};dbname={NAME};charset=utf8mb4"
    values = {"db_dsn": dsn, "db_user": DATABASE["user"], "db_password": DATABASE["password"]}
    values |= {"api_token": "secret-token", "base_path": "/cSolaR/"}
    entries = "".join(f"'{key}' => '{value}', " for key, value in values.items())
    return f"<?php return [{entries}];\n"


def lay_out(root):
    """The document root of the domain, with the files a publish leaves in cSolaR/."""
    portal = root / "cSolaR"
    shutil.copytree(ROOT / "web/public", portal / "public")
    shutil.copytree(ROOT / "web/src", portal / "src", ignore=shutil.ignore_patterns("config.php"))
    shutil.copy(ROOT / "web/.htaccess", portal)
    (portal / "src/config.php").write_text(settings())
    (root / "index.html").write_text(EXISTING)
    for path in (root, *root.rglob("*")):
        path.chmod(0o755 if path.is_dir() else 0o644)


class Hosting:
    def __init__(self, root, cgi=False):
        lay_out(root)
        docker("build", "--quiet", "-t", IMAGE, str(ROOT / "tests/hosting"), timeout=BUILD_TIMEOUT)
        self.name = f"csolar-hosting-{uuid.uuid4().hex[:8]}"
        self.run(root, ["bash", "-c", AS_CGI] if cgi else [])
        self.addresses = {secure: self.address(443 if secure else 80) for secure in (True, False)}
        self.wait()

    def run(self, root, command):
        network = ["--add-host", "host.docker.internal:host-gateway"]
        ports = ["-p", "127.0.0.1::80", "-p", "127.0.0.1::443"]
        docker("create", "--rm", "--name", self.name, *network, *ports, IMAGE, *command)
        # Copied, not mounted: a mount path is looked up on the Docker host.
        docker("cp", f"{root}/.", f"{self.name}:/var/www/html")
        docker("start", self.name)

    def address(self, inner):
        if IN_CONTAINER:
            each = "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}"
            return docker("inspect", "--format", each, self.name), inner
        published = docker("port", self.name, str(inner)).split("\n")[0]
        return "127.0.0.1", int(published.rsplit(":", 1)[1])

    def wait(self):
        deadline = time.monotonic() + TIMEOUT
        while True:
            try:
                return self.request("/", secure=True)
            except OSError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(0.1)

    def connection(self, secure):
        if not secure:
            return http.client.HTTPConnection(*self.addresses[False], timeout=TIMEOUT)
        context = ssl._create_unverified_context()
        return http.client.HTTPSConnection(*self.addresses[True], timeout=TIMEOUT, context=context)

    def request(self, path, secure=True, body=None):
        """Status, Location header and body; redirects are not followed."""
        connection = self.connection(secure)
        method = "GET" if body is None else "POST"
        headers = {"Host": ADDRESS, "X-Api-Token": "secret-token"}
        connection.request(method, path, body, headers)
        response = connection.getresponse()
        answer = response.status, response.getheader("Location"), response.read().decode("latin-1")
        connection.close()
        return answer

    def stop(self):
        docker("rm", "-f", self.name)
