import pytest
from wardell.database import Database


@pytest.fixture
def database(tmp_path):
    db_path = tmp_path / "test.db"
    return Database(db_path)