import os
import pty
import subprocess

import pytest

from tests.python.portal import create_user
from tests.python.website import ROOT, TIMEOUT

TOOL = ["php", str(ROOT / "tools/create_user.php")]


def test_the_sql_holds_a_hash_and_no_password():
    result = create_user(" Anna", "sonnenblume-2026")

    assert result.stdout.startswith(
        "INSERT INTO users (name, password_hash) VALUES ('anna', '$2y$12$"
    )
    assert "ON DUPLICATE KEY UPDATE" in result.stdout
    assert "sonnenblume" not in result.stdout + result.stderr


@pytest.mark.parametrize(
    "name, password",
    [
        ("o'brien", "sonnenblume-2026"),
        ("a" * 33, "sonnenblume-2026"),
        ("anna", "elf-zeichen"),
        ("anna", "ä" * 37),
    ],
)
def test_a_bad_name_or_password_prints_no_sql(name, password):
    result = create_user(name, password)

    assert (result.returncode, result.stdout) == (1, "")
    assert result.stderr


@pytest.mark.parametrize("arguments", [[], ["anna", "sonnenblume-2026"]])
def test_the_password_is_not_taken_from_the_command_line(arguments):
    result = subprocess.run(TOOL + arguments, input="", capture_output=True, timeout=TIMEOUT)

    assert (result.returncode, result.stdout) == (1, b"")


def read_until(terminal, text):
    seen = b""
    while text not in seen:
        seen += os.read(terminal, 1024)
    return seen


def type_entries(terminal, entries):
    """Answers each prompt and returns what the screen showed."""
    screen = b""
    for entry in entries:
        screen += read_until(terminal, b": ")
        os.write(terminal, f"{entry}\n".encode())
    return screen


def type_at_terminal(entries):
    """Runs the tool with a terminal for input and prompts; returns SQL, screen and status."""
    terminal, device = pty.openpty()
    process = subprocess.Popen([*TOOL, "anna"], stdin=device, stderr=device, stdout=subprocess.PIPE)
    screen = type_entries(terminal, entries)
    sql = process.communicate(timeout=TIMEOUT)[0]
    screen += os.read(terminal, 1024)
    os.close(device)
    os.close(terminal)
    return sql, screen, process.returncode


def test_a_typed_password_is_asked_twice_and_not_shown():
    sql, screen, status = type_at_terminal(["sonnenblume-2026"] * 2)

    assert status == 0 and sql.startswith(b"INSERT INTO users")
    assert b"sonnenblume" not in screen


def test_two_different_entries_print_no_sql():
    sql, _, status = type_at_terminal(["sonnenblume-2026", "sonnenblume-2027"])

    assert (sql, status) == (b"", 1)
