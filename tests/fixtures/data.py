from __future__ import annotations

import functools
import shutil
import textwrap
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, cast

import pytest

if TYPE_CHECKING:
    type WriteTreeFile = str | Path | tuple[str | Path, str | bytes]
    type WriteTreeOutput = tuple[Path, tuple[Path, ...]]

    class WriteTree(Protocol):
        def __call__(
            self,
            *args: WriteTreeFile,
            chdir: bool = False,
        ) -> WriteTreeOutput: ...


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


def _write_tree_files(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    *files: WriteTreeFile,
    chdir: bool = False,
) -> WriteTreeOutput:
    paths: list[Path] = []
    for file in files:
        name, text = (file, "") if isinstance(file, str | Path) else file
        name = Path(name)
        if name.is_absolute():
            msg = f"File path must be relative: {name}"
            raise ValueError(msg)
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            msg = f"File path must be relative to {root}: {name}"
            raise ValueError(msg)
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            path.write_bytes(text)
        else:
            text = textwrap.dedent(text).strip()
            if text:
                text += "\n"
            path.write_text(text, encoding="utf-8")
        paths.append(path)

    if chdir:
        monkeypatch.chdir(root)
    return root, tuple(paths)


@pytest.fixture
def write_tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> WriteTree:
    """Return a writer for named text or binary files under the temporary directory.

    Filenames accept relative strings or Paths. Absolute names and paths resolving
    outside the temporary root raise ValueError.
    Bare filenames create empty files.
    Text is dedented, stripped, and given a final newline when nonempty; bytes are
    written unchanged. Parent directories are created.
    Set ``chdir=True`` to change to the root until test teardown using monkeypatch.
    The default leaves the working directory unchanged.

    Returns:
        A callable returning the temporary root and written paths in input order.
    """
    return functools.partial(_write_tree_files, tmp_path, monkeypatch)
