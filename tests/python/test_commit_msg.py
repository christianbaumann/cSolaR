import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]


def commit_msg(subject, tmp_path):
    message = tmp_path / "message"
    message.write_text(subject + "\n", encoding="utf-8")
    hook = ROOT / ".githooks" / "commit-msg"
    return subprocess.run([hook, message], cwd=ROOT, capture_output=True, timeout=10).returncode


@pytest.mark.parametrize("subject", ["✨ Add export", "✨ (ingest): Store values"])
def test_gitmoji_subject_passes(subject, tmp_path):
    assert commit_msg(subject, tmp_path) == 0


@pytest.mark.parametrize("subject", ["Add export", "✨Add export", "✨ (Ingest) Store values"])
def test_other_subject_is_rejected(subject, tmp_path):
    assert commit_msg(subject, tmp_path) == 1
