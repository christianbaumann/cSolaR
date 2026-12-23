"""A clean repository holding the website and the publish script, with its settings."""

import os
import shutil
import subprocess

from tests.python.ftps import PASSWORD, USER
from tests.python.website import ROOT

TARGET = "cSolaR"
TIMEOUT = 30


def git(repository, *arguments):
    command = ["git", "-C", str(repository), "-c", "core.quotepath=off", *arguments]
    result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=TIMEOUT)
    return result.stdout


class Publisher:
    def __init__(self, directory):
        self.root = directory
        shutil.copytree(
            ROOT / "web", directory / "web", ignore=shutil.ignore_patterns("config.php")
        )
        (directory / "tools").mkdir()
        shutil.copy(ROOT / "tools/deploy.sh", directory / "tools")
        shutil.copy(ROOT / ".gitignore", directory)
        self.commit()

    def commit(self):
        git(self.root, "init", "--quiet")
        git(self.root, "add", ".")
        author = ["-c", "user.name=test", "-c", "user.email=test@example.org"]
        git(self.root, *author, "commit", "--quiet", "--no-gpg-sign", "--no-verify", "-m", "site")

    def settings(self, address, target=TARGET):
        local = self.root / "local"
        local.mkdir(exist_ok=True)
        (local / "deploy.env").write_text(f"DEPLOY_HOST={address}\nDEPLOY_TARGET={target}\n")
        netrc = local / "deploy.netrc"
        netrc.write_text(f"machine 127.0.0.1 login {USER} password {PASSWORD}\n")
        netrc.chmod(0o600)

    def website_files(self, folder=f"{TARGET}/"):
        """What belongs on the host: path on the host to content."""
        paths = git(self.root, "ls-files", "web/.htaccess", "web/public", "web/src").split("\n")
        return {
            f"{folder}{path.removeprefix('web/')}": (self.root / path).read_bytes()
            for path in filter(None, paths)
        }

    def publish(self, certificate=None):
        env = {key: value for key, value in os.environ.items() if not key.startswith("DEPLOY_")}
        if certificate:
            env["DEPLOY_CACERT"] = str(certificate)
        command = ["bash", str(self.root / "tools/deploy.sh")]
        return subprocess.run(command, env=env, capture_output=True, text=True, timeout=TIMEOUT)
