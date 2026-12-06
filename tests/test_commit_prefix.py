from bundlewrap_commit_hooks.prefix_commit import find_common_directory, get_prefix_from_files


def test_single_bundle():
    CHANGED_FILES = [
        'bundles/xyz/items.py',
        'bundles/xyz/metadata.py',
        'bundles/xyz/files/foo.txt'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bundles/xyz: '


def test_single_bundle_no_files():
    CHANGED_FILES = [
        'bundles/xyz/items.py',
        'bundles/xyz/metadata.py',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bundles/xyz: '


def test_multiple_bundles():
    CHANGED_FILES = [
        'bundles/bundle1/items.py',
        'bundles/bundle2/metadata.py',
        'bundles/bundle3/files/foo.txt'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bundles: '


def test_multiple_bundles_and_root_files_changed():
    CHANGED_FILES = [
        'bundles/bundle1/items.py',
        'bundles/bundle2/metadata.py',
        'bundles/bundle3/files/foo.txt',
        'README.md'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '


def test_root_single_file_changed():
    CHANGED_FILES = [
        'README.md'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '


def test_root_multiple_files_changed():
    CHANGED_FILES = [
        'README.md',
        '.gitignore'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '


def test_invalid_files_passed():
    CHANGED_FILES = [
        '',
        '.'
    ]

    common_directory = find_common_directory(CHANGED_FILES)

    assert common_directory is None


def test_single_file_changed():
    CHANGED_FILES = [
        'docs/README.md'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'docs: '


def test_node_single_file_changed():
    CHANGED_FILES = [
        'nodes/my_awesome_node.toml'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'nodes/my_awesome_node: '


def test_group_single_file_changed():
    CHANGED_FILES = [
        'groups/my_awesome_group.toml'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'groups/my_awesome_group: '


def test_item_single_file_changed():
    CHANGED_FILES = [
        'items/my_awesome_item.py'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'items/my_awesome_item: '


def test_libs_single_file_changed():
    CHANGED_FILES = [
        'libs/tools.py'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'libs/tools: '


def test_data_single_file_changed():
    CHANGED_FILES = [
        'data/bundle/my_awesome_file.txt'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'data/bundle/my_awesome_file: '


def test_data_multiple_files_same_bundle_changed():
    CHANGED_FILES = [
        'data/bundle/my_awesome_file.txt',
        'data/bundle/my_awesome_file_2.txt',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'data/bundle: '


def test_data_multiple_files_different_bundle_changed():
    CHANGED_FILES = [
        'data/bundle/my_awesome_file.txt',
        'data/xyz/key.asc',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'data: '


def test_forgejo_workflows_changed():
    CHANGED_FILES = [
        '.forgejo/workflows/ci.yml'
    ]

    assert (find_common_directory(CHANGED_FILES) == '.forgejo/workflows')

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'ci: '


def test_github_workflows_changed():
    CHANGED_FILES = [
        '.github/workflows/ci.yml'
    ]

    assert (find_common_directory(CHANGED_FILES) == '.github/workflows')

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'ci: '


def test_gitlab_ci_changed():
    CHANGED_FILES = [
        '.gitlab-ci.yml'
    ]

    assert (find_common_directory(CHANGED_FILES) == '.gitlab-ci.yml')

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'ci: '

    CHANGED_FILES = [
        '.gitlab-ci.yaml'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'ci: '


def test_scripts_changed():
    CHANGED_FILES = [
        'scripts/passwords-for'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'scripts: '


def test_dot_files_changed():
    CHANGED_FILES = [
        '.gitignore',
        '.editorconfig'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '


def test_nodes_py_changed():
    CHANGED_FILES = [
        'nodes.py',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'nodes: '


def test_groups_py_changed():
    CHANGED_FILES = [
        'groups.py',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'groups: '


def test_node_and_groups_py_changed():
    CHANGED_FILES = [
        'nodes.py',
        'groups.py',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '


def test_secrets_changed():
    CHANGED_FILES = [
        '.secrets.cfg',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'secrets: '


def test_magic_strings_changed():
    CHANGED_FILES = [
        'magic_strings.py',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'magic_strings: '


def test_secrets_and_magic_strings_changed():
    CHANGED_FILES = [
        '.secrets.cfg',
        'magic_strings.py',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '


def test_single_jetbrains_file_changed():
    CHANGED_FILES = [
        '.idea/inspectionProfiles/Bundlewrap.xml'
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '


def test_multiple_jetbrains_files_changed():
    CHANGED_FILES = [
        '.idea/inspectionProfiles/Bundlewrap.xml',
        '.idea/misc.xml',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '

def test_single_vscode_file_changed():
    CHANGED_FILES = [
        '.vscode/foo.json',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '


def test_idea_folder_changed():
    CHANGED_FILES = [
        '.idea/',
    ]

    prefix = get_prefix_from_files(CHANGED_FILES)

    assert prefix == 'bw: '
