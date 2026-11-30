"""Isolate the test suite from any developer MySQL installation."""
import pytest


@pytest.fixture(autouse=True)
def isolated_test_database(tmp_path, monkeypatch):
    """Use a fresh SQLite file for each test; production defaults remain MySQL."""
    from laboratory.settings import get_settings
    from laboratory.storage import get_engine

    get_engine.cache_clear()
    get_settings.cache_clear()
    monkeypatch.setenv("LAB_DATABASE_URL", f"sqlite:///{tmp_path / 'laboratory-test.db'}")
    get_settings.cache_clear()
    yield
    get_engine.cache_clear()
    get_settings.cache_clear()
