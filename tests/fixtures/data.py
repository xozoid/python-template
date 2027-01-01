from __future__ import annotations

import shutil
from pathlib import Path
from typing import cast

import pytest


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
