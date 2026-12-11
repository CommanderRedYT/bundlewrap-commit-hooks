from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import argparse
import re
import subprocess

# Directories which will be tried to be checked inside
MAGIC_BUNDLEWRAP_DIRECTORIES = [
    'data',
    'groups',
    'hooks',
    'items',
    'libs',
    'nodes',
]

MAGIC_BUNDLEWRAP_FILES = [
    'nodes.py',
    'groups.py',
    'magic_strings.py',
    '.secrets.cfg',
]

CI_FILES_MATCHES = {
    re.compile(r"^\.gitlab-ci\.ya?ml$"),
    re.compile(r"^\.github/workflows/[^/]+\.ya?ml$"),
    re.compile(r"^\.forgejo/workflows/[^/]+\.ya?ml$"),
}

CI_DIR_MATCHES = {
    re.compile(r"^\.github/workflows/?$"),
    re.compile(r"^\.forgejo/workflows/?$"),
}


def matches_any_ci_file(filename: str) -> bool:
    return any(pattern.match(filename) for pattern in CI_FILES_MATCHES)


def matches_any_ci_dir(dirname: str) -> bool:
    return any(pattern.match(dirname) for pattern in CI_DIR_MATCHES)


def get_staged_files() -> list[str]:  # pragma: no cover
    """Get list of staged files from git."""
    try:
        result = subprocess.run(
            ['git', 'diff', '--cached', '--name-only', '--diff-filter=ACM'],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip().split('\n') if result.stdout.strip() else []
    except subprocess.CalledProcessError:
        return []


def find_common_directory(files: list[str]) -> str | None:
    """
    Find the deepest common directory path for all files.
    Ignores directories starting with a dot (., .., .git, etc).

    Examples:
        - 'bundles/web/items.py', 'bundles/web/config.py' -> 'bundles/web'
        - 'bundles/web/items.py', 'bundles/api/config.py' -> 'bundles'
        - 'src/main.py' -> 'src'
        - 'README.md' -> None (no directory)
        - 'bundles/web/items.py', '.github/workflows/test.yml' -> None (dot-prefixed file)
    """
    valid_files = []

    # Filter out files in dot-prefixed directories
    for file in files:
        if not file:
            continue
        parts = Path(file).parts
        if parts:
            if len(parts) > 1 and parts[0].startswith('.') and not matches_any_ci_file(file):
                continue

            valid_files.append(parts)

    # If no valid files, return None
    if not valid_files:
        return None

    # If only one file, return its directory (excluding the filename)
    if len(valid_files) == 1:
        parts = valid_files[0]
        # If it's just a root-level file, return None
        if len(parts) <= 1:
            if matches_any_ci_file(parts[0]):
                return parts[0]

            if parts[0] in MAGIC_BUNDLEWRAP_FILES:
                return parts[0]

            return None

        if parts[0] in MAGIC_BUNDLEWRAP_DIRECTORIES:
            return str(Path(*parts[:-1], Path(parts[-1]).stem))
        else:
            return str(Path(*parts[:-1]))

    # Find common prefix across all file paths (excluding filename)
    all_dirs = [parts[:-1] for parts in valid_files]  # Remove filename from each

    # Find the common prefix of all directory paths
    common_prefix = []
    for i in range(min(len(d) for d in all_dirs)):
        if all(d[i] == all_dirs[0][i] for d in all_dirs):
            common_prefix.append(all_dirs[0][i])
        else:
            break

    # Return None if no common directory, or the common path
    if not common_prefix:
        return None

    return str(Path(*common_prefix))


def generate_prefix(directory: str | None) -> str | None:
    """
    Generate commit message prefix based on directory.

    Returns:
        'directory: ' if a directory exists, None otherwise
    """
    if directory:
        return f'{directory}: '
    return 'bw: '


def get_prefix_from_files(staged_files: list[str]) -> str | None:
    common_dir = find_common_directory(staged_files)

    if common_dir and (matches_any_ci_file(common_dir) or matches_any_ci_dir(common_dir)):
        return 'ci: '

    if common_dir and common_dir in MAGIC_BUNDLEWRAP_FILES:
        return f'{Path(common_dir).stem.lstrip(".")}: '

    # Generate prefix
    prefix = generate_prefix(common_dir)

    return prefix


def main(argv: Sequence[str] | None = None) -> int:  # pragma: no cover
    parser = argparse.ArgumentParser(
        description='Prefix commit message based on staged file paths'
    )
    parser.add_argument(
        'commit_msg_source',
        help='Path to the commit message file (passed by git hook)',
    )
    parser.add_argument('source', nargs='?', help='Source of the commit (optional)')
    parser.add_argument(
        'sha', nargs='?', help='SHA-1 of the commit being amended (optional)'
    )
    args = parser.parse_args(argv)

    commit_msg_file = Path(args.commit_msg_source)

    # Read the current commit message
    try:
        commit_msg = commit_msg_file.read_text()
    except FileNotFoundError:
        return 0

    # Skip if message is empty or already has a prefix
    if not commit_msg.strip() or commit_msg.strip().startswith('['):
        return 0

    # Get staged files and find common directory
    staged_files = get_staged_files()

    if not staged_files:
        return 0

    prefix = get_prefix_from_files(staged_files)

    # If we have a prefix, prepend it to the commit message
    if not prefix:
        return 0

    if commit_msg.lstrip().startswith(prefix):
        return 0

    new_msg = f'{prefix}{commit_msg}'
    commit_msg_file.write_text(new_msg)

    return 0


if __name__ == '__main__':  # pragma: no cover
    raise SystemExit(main())
