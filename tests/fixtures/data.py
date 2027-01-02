from __future__ import annotations

import functools
import shutil
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, cast

import pytest

if TYPE_CHECKING:

    type Root = Path
    type WriteTreeFile = str | tuple[str, str | bytes]
    type WriteTreeOutput = tuple[Root, tuple[Path, ...]]

    class WriteTree(Protocol):
        def __call__(self, *args: WriteTreeFile) -> WriteTreeOutput: ...


@pytest.fixture(scope="session")
def data_path() -> Path:
    """Return the directory containing test data."""
    return Path(__file__).parents[1] / "data"


@pytest.fixture
def data(tmp_path: Path, request: pytest.FixtureRequest, data_path: Path) -> Path:
    """Copy the selected test data into a temporary directory.

    Returns:
        The temporary directory.
    """
    topic = request.path.stem.removeprefix("test_")
    default = request.node.name.removeprefix("test_")
    case = cast("str", getattr(request, "param", default))
    source = data_path / topic / case
    if source.is_dir():
        shutil.copytree(source, tmp_path, dirs_exist_ok=True)
    else:
        shutil.copyfile(source, tmp_path / source.name)
    return tmp_path


@pytest.fixture
def write_tree(tmp_path: Path) -> WriteTree:
    """Return a writer for files under the temporary directory.

    Returns:
        A callable that writes each relative path's text, creating parents.

    """
    return functools.partial(write_tree_files, tmp_path)


def write_tree_files(root: Root, *files: WriteTreeFile) -> WriteTreeOutput:
    paths: list[Path] = []
    for file in files:
        if isinstance(file, tuple):
            name, text = file
        else:
            name = file
            text = ""
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            path.write_bytes(text)
        else:
            if not text.endswith("\n"):
                text += "\n"
            path.write_text(text, encoding="utf-8")
        paths.append(path)

    return root, tuple(paths)
