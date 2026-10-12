"""Tests for lsp (EC602 HW2). Starter file: keep the harness, replace the examples.

How this works: each test runs the program as a separate process, the same way
the shell would, and looks at what came back: standard output, standard error,
and the exit status.

Run the tests from the directory that contains lsp.py:

    uv run pytest

The grader runs this same file against other versions of lsp.py, so do not
change how PROG is found.
"""

import os
import stat
import subprocess
import sys
import time

import pytest

PROG = os.path.abspath(os.environ.get("LSP", "lsp.py"))

# Every file in the fixture gets this modification time, so a test can say
# what the time column must contain. time.localtime, because that is what the
# specification says the column shows.
STAMP = 1_735_700_000
WHEN = time.strftime("%Y-%m-%d %H:%M", time.localtime(STAMP))


def run(*args):
    """Run lsp with ARGS. Returns (stdout, stderr, exit status)."""
    r = subprocess.run([sys.executable, PROG, *args], capture_output=True, text=True)
    return r.stdout, r.stderr, r.returncode


@pytest.fixture
def tree(tmp_path):
    """A directory with a known set of entries, and the current directory set to it.

    This is the directory that the test cases in SPEC.md are written against.
    Permissions and modification times are set explicitly, because a test of
    `-l` has to know what they are.
    """
    (tmp_path / "apple").write_text("hello")
    (tmp_path / "Banana").write_text("")
    (tmp_path / "notes.txt").write_text("a\nb\n")
    (tmp_path / ".hidden").write_text("x")
    (tmp_path / "sub").mkdir()
    for name in ("apple", "Banana", "notes.txt", ".hidden"):
        os.chmod(tmp_path / name, 0o644)
        os.utime(tmp_path / name, (STAMP, STAMP))
    os.chmod(tmp_path / "sub", 0o755)
    os.utime(tmp_path / "sub", (STAMP, STAMP))
    old = os.getcwd()
    os.chdir(tmp_path)
    yield tmp_path
    os.chdir(old)


# Two examples. Each test is a function whose name starts with `test_`, and a
# test passes if every `assert` in it is true.

def test_01_default_lists_visible_entries_in_code_point_order(tree):
    out, err, code = run()
    assert out == "Banana\napple\nnotes.txt\nsub\n"
    assert err == ""
    assert code == 0


def test_09_missing_path_is_reported_on_stderr(tree):
    out, err, code = run("nope")
    assert out == ""
    assert err == "lsp: nope: No such file or directory\n"
    assert code == 1


# Your tests go below: one per numbered case in SPEC.md, then your own.
def test_02_directory_argument(tree):
    out, err, code = run("sub")
    assert out == ""
    assert err == ""
    assert code == 0

    out, err, code = run(".")
    assert out == "Banana\napple\nnotes.txt\nsub\n"
    assert err == ""
    assert code == 0


def test_03_all_option(tree):
    out, err, code = run("-a")
    assert out == ".\n..\n.hidden\nBanana\napple\nnotes.txt\nsub\n"
    assert err == ""
    assert code == 0


def test_04_dot_in_middle_is_not_hidden(tree):
    out, err, code = run()
    assert "notes.txt\n" in out
    assert ".hidden\n" not in out
    assert err == ""
    assert code == 0


def test_05_reverse_order(tree):
    out, err, code = run("-r")
    assert out == "sub\nnotes.txt\napple\nBanana\n"
    assert err == ""
    assert code == 0


def test_06_all_reverse_order(tree):
    out, err, code = run("-a", "-r")
    assert out == "sub\nnotes.txt\napple\nBanana\n.hidden\n..\n.\n"
    assert err == ""
    assert code == 0


def test_07_long_format_files(tree):
    out, err, code = run("-l")
    lines = out.splitlines()

    assert len(lines) == 4
    assert lines[0] == f"-rw-r--r--        0 {WHEN} Banana"
    assert lines[1] == f"-rw-r--r--        5 {WHEN} apple"
    assert lines[2] == f"-rw-r--r--        4 {WHEN} notes.txt"
    assert err == ""
    assert code == 0


def test_08_long_format_directory(tree):
    out, err, code = run("-l")
    lines = out.splitlines()

    assert len(lines) == 4
    assert lines[3].startswith("drwxr-xr-x ")
    assert lines[3].endswith(f" {WHEN} sub")
    assert err == ""
    assert code == 0


def test_10_file_as_argument(tree):
    out, err, code = run("apple")
    assert out == "apple\n"
    assert err == ""
    assert code == 0

    out, err, code = run("-l", "apple")
    assert out == f"-rw-r--r--        5 {WHEN} apple\n"
    assert err == ""
    assert code == 0


def test_11_empty_directory(tree):
    out, err, code = run("sub")
    assert out == ""
    assert err == ""
    assert code == 0


def test_12_bad_option(tree):
    out, err, code = run("-z")
    assert out == ""
    assert "usage" in err
    assert code == 2


def test_13_combined_options(tree):
    out, err, code = run("-ar")
    assert out == "sub\nnotes.txt\napple\nBanana\n.hidden\n..\n.\n"
    assert err == ""
    assert code == 0


def test_14_repeated_option(tree):
    out, err, code = run("-aa")
    assert out == ".\n..\n.hidden\nBanana\napple\nnotes.txt\nsub\n"
    assert err == ""
    assert code == 0


def test_15_help(tree):
    out, err, code = run("--help")
    assert "usage:" in out
    assert err == ""
    assert code == 0


def test_16_multiple_paths(tree):
    out, err, code = run("apple", "Banana")
    assert out == ""
    assert "usage:" in err
    assert code == 2


@pytest.mark.parametrize("option", ["-h", "--all"])
def test_17_unsupported_options(tree, option):
    out, err, code = run(option)
    assert out == ""
    assert "usage" in err
    assert code == 2


@pytest.mark.parametrize("options", [(), ("-l",)])
def test_18_error_uses_os_reason(tree, options):
    path = "apple/child"
    with pytest.raises(OSError) as caught:
        os.stat(path)
    out, err, code = run(*options, path)
    assert out == ""
    assert err == f"lsp: {path}: {caught.value.strerror}\n"
    assert code == 1


@pytest.mark.parametrize("options", [(), ("-a", "-r"), ("-l",), ("-a", "-l", "-r")])
def test_19_file_argument_spelling_and_options(tree, options):
    out, err, code = run(*options, "./apple")
    expected = f"-rw-r--r--        5 {WHEN} ./apple\n" if "-l" in options else "./apple\n"
    assert out == expected
    assert err == ""
    assert code == 0


def assert_long_listing(tree, out, names):
    """Check metadata from the filesystem, without asserting directory sizes."""
    lines = out.splitlines()
    assert len(lines) == len(names)
    for line, name in zip(lines, names):
        info = os.stat(tree / name)
        mode = stat.filemode(info.st_mode)
        when = time.strftime("%Y-%m-%d %H:%M", time.localtime(info.st_mtime))
        if stat.S_ISDIR(info.st_mode):
            assert line.startswith(f"{mode} ")
            assert line.endswith(f" {when} {name}")
        else:
            assert line == f"{mode} {info.st_size:8d} {when} {name}"


def test_20_all_long_format(tree):
    out, err, code = run("-al")
    assert_long_listing(tree, out, [".", "..", ".hidden", "Banana", "apple", "notes.txt", "sub"])
    assert err == ""
    assert code == 0


def test_21_long_reverse_format(tree):
    out, err, code = run("-lr")
    assert_long_listing(tree, out, ["sub", "notes.txt", "apple", "Banana"])
    assert err == ""
    assert code == 0


def test_22_repeated_long_and_reverse_options(tree):
    out, err, code = run("-llrr")
    assert_long_listing(tree, out, ["sub", "notes.txt", "apple", "Banana"])
    assert err == ""
    assert code == 0


def test_23_size_counts_bytes(tree):
    path = tree / "utf8.txt"
    content = "é🙂".encode("utf-8")
    path.write_bytes(content)
    os.chmod(path, 0o644)
    os.utime(path, (STAMP, STAMP))
    out, err, code = run("-l", "utf8.txt")
    assert out == f"-rw-r--r-- {len(content):8d} {WHEN} utf8.txt\n"
    assert err == ""
    assert code == 0


def test_24_size_field_widens(tree):
    path = tree / "large.bin"
    size = 100_000_000
    # A sparse file exercises a nine-digit size without writing its contents.
    with path.open("wb") as stream:
        stream.truncate(size)
    os.chmod(path, 0o644)
    os.utime(path, (STAMP, STAMP))
    out, err, code = run("-l", "large.bin")
    assert out == f"-rw-r--r-- {size:8d} {WHEN} large.bin\n"
    assert err == ""
    assert code == 0


@pytest.mark.parametrize("options", [(), ("-l",)])
def test_25_unreadable_directory(tree, options):
    path = tree / "denied"
    path.mkdir()
    os.chmod(path, 0)
    try:
        try:
            os.listdir(path)
        except PermissionError as error:
            reason = error.strerror
        else:
            pytest.skip("This environment can list a mode-000 directory (e.g. root).")
        out, err, code = run(*options, "denied")
        assert out == ""
        assert err == f"lsp: denied: {reason}\n"
        assert code == 1
    finally:
        os.chmod(path, 0o755)


def test_26_long_format_uses_directory_argument(tree):
    path = tree / "sub" / "apple"
    content = b"nested content"
    path.write_bytes(content)
    os.chmod(path, 0o640)
    os.utime(path, (STAMP, STAMP))
    out, err, code = run("sub")
    assert out == "apple\n"
    assert err == ""
    assert code == 0
    out, err, code = run("-l", "sub")
    assert out == f"-rw-r----- {len(content):8d} {WHEN} apple\n"
    assert err == ""
    assert code == 0


def test_27_long_metadata_permission_error(tree):
    path = tree / "unsearchable"
    path.mkdir()
    (path / "entry").write_text("x")
    # Read permission permits listing names; missing execute permission blocks stat.
    os.chmod(path, 0o400)
    try:
        try:
            os.listdir(path)
        except PermissionError:
            pytest.skip("This environment cannot list a directory without search permission.")
        try:
            os.stat(path / "entry")
        except PermissionError as error:
            reason = error.strerror
        else:
            pytest.skip("This environment can stat entries without search permission (e.g. root).")
        out, err, code = run("-l", "unsearchable")
        assert out == ""
        assert err == f"lsp: unsearchable: {reason}\n"
        assert code == 1
    finally:
        os.chmod(path, 0o755)
