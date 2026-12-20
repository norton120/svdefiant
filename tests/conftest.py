import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

FAKE_PNG = b"\x89PNG\r\n\x1a\nfake-tile"


class FakeTiles:
    """Tile fetcher stand-in: records requests, never touches the network."""

    def __init__(self, data: bytes | None = FAKE_PNG):
        self.data = data
        self.calls: list[tuple[int, int, int]] = []

    def __call__(self, z: int, x: int, y: int) -> bytes | None:
        self.calls.append((z, x, y))
        return self.data


@pytest.fixture
def fake_tiles():
    return FakeTiles()


@pytest.fixture
def failing_tiles():
    return FakeTiles(data=None)
