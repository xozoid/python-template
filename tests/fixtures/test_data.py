from __future__ import annotations

from pathlib import Path


def test_data_path_points_to_test_data(data_path: Path) -> None:
    assert data_path == Path(__file__).parents[1] / "data"
