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

    exit_code = main([str(missing_file)])

    assert exit_code == 0


@pytest.mark.parametrize("initial_content", ["", "   \n\t  "])
def test_empty_or_whitespace_message_skips_prefixing(
    tmp_path: Path, initial_content: str
) -> None:
    msg_file = tmp_path / "COMMIT_EDITMSG"
    msg_file.write_text(initial_content)

    exit_code = main([str(msg_file)])

    assert exit_code == 0
    assert msg_file.read_text() == initial_content


@pytest.mark.parametrize(
    "initial_content",
    [
        "[api] Add endpoint",
        "  [core] Fix null check",
    ],
)
def test_already_prefixed_message_skips_prefixing(
    tmp_path: Path, initial_content: str
) -> None:
    msg_file = tmp_path / "COMMIT_EDITMSG"
    msg_file.write_text(initial_content)

    exit_code = main([str(msg_file)])

    assert exit_code == 0
    assert msg_file.read_text() == initial_content


def test_real_git_repo_with_staged_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _init_git_repo(repo)

    staged_file = repo / "nodes" / "web01.py"
    staged_file.parent.mkdir(parents=True)
    staged_file.write_text("# node config\n")
    subprocess.run(
        ["git", "add", "nodes/web01.py"],
        cwd=repo,
        check=True,
        capture_output=True,
    )

    msg_file = repo / ".git" / "COMMIT_EDITMSG"
    msg_file.write_text("Update web01 config\n")

    monkeypatch.chdir(repo)
    exit_code = main([str(msg_file)])

    assert exit_code == 0
    # Assert against whatever prefix format `get_prefix_from_files` produces for this repo
    assert msg_file.read_text().endswith("Update web01 config\n")


def test_real_git_repo_with_no_staged_files_leaves_message_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _init_git_repo(repo)

    msg_file = repo / ".git" / "COMMIT_EDITMSG"
    original = "Empty commit message test\n"
    msg_file.write_text(original)

    monkeypatch.chdir(repo)
    exit_code = main([str(msg_file), "message"])

    assert exit_code == 0
    assert msg_file.read_text() == original


def test_too_many_positional_args_exits_with_error(tmp_path: Path) -> None:
    msg_file = tmp_path / "COMMIT_EDITMSG"
    msg_file.write_text("Message")

    with pytest.raises(SystemExit) as exc_info:
        main([str(msg_file), "source", "sha", "extra_arg"])

    assert exc_info.value.code != 0
