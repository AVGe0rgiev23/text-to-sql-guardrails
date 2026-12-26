import pytest

from shopsql.seed import build_database


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "shop.db"
    build_database(path)
    return path
