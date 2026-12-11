import subprocess
from pathlib import Path

import pytest

from bundlewrap_commit_hooks.prefix_commit import main


def _init_git_repo(repo_dir: Path) -> None:
    subprocess.run(["git", "init"], cwd=repo_dir, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=repo_dir,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=repo_dir,
        check=True,
        capture_output=True,
    )


def test_missing_commit_msg_file_returns_zero(tmp_path: Path) -> None:
    missing_file = tmp_path / "COMMIT_EDITMSG"

    assert main([str(missing_file)]) == 0


@pytest.mark.parametrize("initial_content", ["", "   \n\t  "])
def test_empty_or_whitespace_message_skips_prefixing(
    tmp_path: Path, initial_content: str
) -> None:
    msg_file = tmp_path / "COMMIT_EDITMSG"
    msg_file.write_text(initial_content)

    assert main([str(msg_file)]) == 0
    assert msg_file.read_text() == initial_content


@pytest.mark.parametrize(
    "initial_content",
    [
        "[api] Add endpoint",
        "  [core] Fix null check",
    ],
)
def test_bracket_prefixed_message_skips_prefixing(
    tmp_path: Path, initial_content: str
) -> None:
    msg_file = tmp_path / "COMMIT_EDITMSG"
    msg_file.write_text(initial_content)

    assert main([str(msg_file)]) == 0
    assert msg_file.read_text() == initial_content


def test_no_staged_files_leaves_message_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _init_git_repo(repo)

    msg_file = repo / ".git" / "COMMIT_EDITMSG"
    original = "Empty commit message test\n"
    msg_file.write_text(original)

    monkeypatch.chdir(repo)
    assert main([str(msg_file), "message"]) == 0
    assert msg_file.read_text() == original


def test_staged_magic_dir_file_prefixes_once_on_first_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _init_git_repo(repo)

    staged = repo / "nodes" / "web01.py"
    staged.parent.mkdir(parents=True)
    staged.write_text("# node config\n")
    subprocess.run(
        ["git", "add", "nodes/web01.py"],
        cwd=repo,
        check=True,
        capture_output=True,
    )

    msg_file = repo / ".git" / "COMMIT_EDITMSG"
    msg_file.write_text("Update web01 config\n")

    monkeypatch.chdir(repo)
    assert main([str(msg_file)]) == 0
    assert msg_file.read_text() == "nodes/web01: Update web01 config\n"


def test_rebase_with_same_staged_file_must_not_double_prefix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _init_git_repo(repo)

    base = repo / "base.txt"
    base.write_text("base\n")
    subprocess.run(["git", "add", "base.txt"], cwd=repo, check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "-m", "Base commit"],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    subprocess.run(["git", "branch", "-M", "main"], cwd=repo, check=True, capture_output=True)

    subprocess.run(
        ["git", "checkout", "-b", "feature"],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    feat = repo / "nodes" / "app01.py"
    feat.parent.mkdir(parents=True)
    feat.write_text("v1\n")
    subprocess.run(
        ["git", "add", "nodes/app01.py"],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "commit", "-m", "Add app01"],
        cwd=repo,
        check=True,
        capture_output=True,
    )

    # Stage an amendment so get_staged_files() sees `nodes/app01.py` on the first run
    feat.write_text("v2\n")
    subprocess.run(
        ["git", "add", "nodes/app01.py"],
        cwd=repo,
        check=True,
        capture_output=True,
    )

    monkeypatch.chdir(repo)
    msg_file = repo / ".git" / "COMMIT_EDITMSG"
    msg_file.write_text("Update app01\n")

    assert main([str(msg_file)]) == 0
    first_pass = msg_file.read_text()
    assert first_pass == "nodes/app01: Update app01\n"

    # Commit staged changes so the working tree/index is clean before switching branches
    subprocess.run(
        ["git", "commit", "-m", "Amend app01"],
        cwd=repo,
        check=True,
        capture_output=True,
    )

    # Advance main and rebase feature
    subprocess.run(["git", "checkout", "main"], cwd=repo, check=True, capture_output=True)
    base.write_text("base v2\n")
    subprocess.run(["git", "add", "base.txt"], cwd=repo, check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "-m", "Advance main"],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    subprocess.run(["git", "checkout", "feature"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "rebase", "main"], cwd=repo, check=True, capture_output=True)

    # Re-stage the file and run hook again on the already-prefixed message
    feat.write_text("v3\n")
    subprocess.run(
        ["git", "add", "nodes/app01.py"],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    msg_file.write_text(first_pass)
    assert main([str(msg_file), "rebase"]) == 0

    # Fails until duplicate prefix detection is implemented
    assert msg_file.read_text() == first_pass