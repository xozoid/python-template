from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from tests.fixtures.data import WriteTree, WriteTreeFile


def test_data_path_points_to_test_data(data_path: Path) -> None:
    assert data_path == Path(__file__).parents[1] / "data"


@pytest.mark.parametrize(
    ("file", "expected"),
    [
        pytest.param("sample", b"", id="bare-filename"),
        pytest.param(("sample", ""), b"", id="empty-text"),
        pytest.param(("sample", b""), b"", id="empty-bytes"),
        pytest.param(("sample", " \t\n"), b"", id="whitespace-only"),
        pytest.param(
            ("sample", "hello"),
            b"hello\n",
            id="plain-text",
        ),
        pytest.param(
            ("sample", "hello\n"),
            b"hello\n",
            id="trailing-newline",
        ),
        pytest.param(
            ("sample", "\nhello\n\n"),
            b"hello\n",
            id="surrounding-newlines",
        ),
        pytest.param(
            ("sample", "  hello  "),
            b"hello\n",
            id="surrounding-spaces",
        ),
        pytest.param(
            ("sample", "first\n    second"),
            b"first\n    second\n",
            id="relative-indentation",
        ),
        pytest.param(
            (
                "sample",
                """
                first
                    second
                """,
            ),
            b"first\n    second\n",
            id="dedented-text",
        ),
        pytest.param(
            (
                "sample",
                """\
                first
                    second
                """,
            ),
            b"first\n    second\n",
            id="dedented-text-without-leading-newline",
        ),
        pytest.param(
            (
                "sample",
                """\
                first

                last
                """,
            ),
            b"first\n\nlast\n",
            id="blank-line",
        ),
        pytest.param(
            ("sample", "café"),
            "café\n".encode(),
            id="unicode-text",
        ),
        pytest.param(
            ("sample", b"\x00\xff \n"),
            b"\x00\xff \n",
            id="binary-content",
        ),
    ],
)
def test_write_tree_writes_content(
    write_tree: WriteTree,
    tmp_path: Path,
    file: WriteTreeFile,
    expected: bytes,
) -> None:
    root, paths = write_tree(file)

    assert root == tmp_path
    assert paths == (tmp_path / "sample",)
    assert paths[0].read_bytes() == expected


@pytest.mark.parametrize("name", [Path("sample"), Path("nested/sample")])
def test_write_tree_accepts_bare_relative_path(
    write_tree: WriteTree,
    tmp_path: Path,
    name: Path,
) -> None:
    root, paths = write_tree(name)

    assert root == tmp_path
    assert paths == (tmp_path / name,)
    assert paths[0].read_bytes() == b""


@pytest.mark.parametrize(
    ("content", "expected"),
    [("", b""), ("hello", b"hello\n"), (b"", b""), (b"\xff", b"\xff")],
)
def test_write_tree_accepts_relative_path_with_content(
    write_tree: WriteTree,
    tmp_path: Path,
    content: str | bytes,
    expected: bytes,
) -> None:
    root, paths = write_tree((Path("nested/sample"), content))

    assert root == tmp_path
    assert paths == (tmp_path / "nested/sample",)
    assert paths[0].read_bytes() == expected


@pytest.mark.parametrize("path_type", [str, Path])
def test_write_tree_rejects_bare_absolute_path(
    write_tree: WriteTree,
    tmp_path: Path,
    path_type: type[str | Path],
) -> None:
    destination = tmp_path / "absolute"

    with pytest.raises(ValueError, match="File path must be relative"):
        write_tree(path_type(destination))

    assert not destination.exists()


@pytest.mark.parametrize("path_type", [str, Path])
@pytest.mark.parametrize("content", ["hello", b"\xff"])
def test_write_tree_rejects_absolute_path_with_content(
    write_tree: WriteTree,
    tmp_path: Path,
    path_type: type[str | Path],
    content: str | bytes,
) -> None:
    destination = tmp_path / "absolute"

    with pytest.raises(ValueError, match="File path must be relative"):
        write_tree((path_type(destination), content))

    assert not destination.exists()


@pytest.mark.parametrize("path_type", [str, Path])
@pytest.mark.parametrize("name", ["../escaped", "nested/../../escaped"])
def test_write_tree_rejects_parent_escape(
    write_tree: WriteTree,
    tmp_path: Path,
    path_type: type[str | Path],
    name: str,
) -> None:
    destination = tmp_path.parent / "escaped"

    with pytest.raises(ValueError, match="File path must be relative to"):
        write_tree((path_type(name), "hello"))

    assert not destination.exists()
    assert not (tmp_path / "nested").exists()


def test_write_tree_rejects_directory_symlink_escape(
    write_tree: WriteTree,
    tmp_path: Path,
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    outside = tmp_path_factory.mktemp("outside")
    (tmp_path / "link").symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match="File path must be relative to"):
        write_tree("link/nested/escaped")

    assert list(outside.iterdir()) == []


def test_write_tree_rejects_file_symlink_escape(
    write_tree: WriteTree,
    tmp_path: Path,
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    outside = tmp_path_factory.mktemp("outside") / "existing"
    outside.write_bytes(b"original")
    (tmp_path / "link").symlink_to(outside)

    with pytest.raises(ValueError, match="File path must be relative to"):
        write_tree((Path("link"), b"replacement"))

    assert outside.read_bytes() == b"original"


def test_write_tree_allows_parent_component_within_root(
    write_tree: WriteTree,
    tmp_path: Path,
) -> None:
    root, paths = write_tree((Path("nested/../sample"), "hello"))

    assert root == tmp_path
    assert paths == (tmp_path / "sample",)
    assert paths[0].read_bytes() == b"hello\n"


def test_write_tree_allows_symlink_within_root(
    write_tree: WriteTree,
    tmp_path: Path,
) -> None:
    target = tmp_path / "target"
    target.mkdir()
    (tmp_path / "link").symlink_to(target, target_is_directory=True)

    root, paths = write_tree(("link/sample", "hello"))

    assert root == tmp_path
    assert paths == (target / "sample",)
    assert paths[0].read_bytes() == b"hello\n"


def test_write_tree_creates_nested_files_in_input_order(
    write_tree: WriteTree,
    tmp_path: Path,
) -> None:
    root, paths = write_tree(
        ("nested/deeper/message.txt", "hello"),
        "nested/empty",
        ("payload.bin", b"\xff"),
    )

    assert root == tmp_path
    assert paths == (
        tmp_path / "nested/deeper/message.txt",
        tmp_path / "nested/empty",
        tmp_path / "payload.bin",
    )
    assert paths[0].read_bytes() == b"hello\n"
    assert paths[1].read_bytes() == b""
    assert paths[2].read_bytes() == b"\xff"


def test_write_tree_without_files(write_tree: WriteTree, tmp_path: Path) -> None:
    root, paths = write_tree()

    assert root == tmp_path
    assert paths == ()
    assert list(root.iterdir()) == []


@pytest.mark.parametrize("chdir", [None, False, True])
@pytest.mark.parametrize("files", [(), ("sample",)])
def test_write_tree_changes_directory_only_when_requested(
    write_tree: WriteTree,
    chdir: bool | None,
    files: tuple[str, ...],
) -> None:
    original_directory = Path.cwd()

    root, paths = (
        write_tree(*files) if chdir is None else write_tree(*files, chdir=chdir)
    )

    assert Path.cwd() == (root if chdir else original_directory)
    assert all(path.is_file() for path in paths)


def test_write_tree_reuses_root_and_overwrites_files(
    write_tree: WriteTree,
    tmp_path: Path,
) -> None:
    write_tree(("nested/existing.txt", "original"), "untouched")

    root, paths = write_tree(("nested/existing.txt", b"replacement"), "nested/new")

    assert root == tmp_path
    assert paths == (tmp_path / "nested/existing.txt", tmp_path / "nested/new")
    assert paths[0].read_bytes() == b"replacement"
    assert paths[1].read_bytes() == b""
    assert (tmp_path / "untouched").read_bytes() == b""


def test_write_tree_repeated_filename_keeps_last_content(
    write_tree: WriteTree,
    tmp_path: Path,
) -> None:
    root, paths = write_tree(("sample", "first"), ("sample", "last"))

    assert root == tmp_path
    assert paths == (
        tmp_path / "sample",
        tmp_path / "sample",
    )
    assert paths[0].read_bytes() == b"last\n"


def test_write_tree_raises_when_parent_is_a_file(write_tree: WriteTree) -> None:
    write_tree("parent")

    with pytest.raises(FileExistsError):
        write_tree("parent/child")
