import pytest

from app.config import normalize_database_url


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("postgres://db.example/guia", "postgresql+psycopg://db.example/guia"),
        ("postgresql://db.example/guia", "postgresql+psycopg://db.example/guia"),
        ("sqlite:///guia.db", "sqlite:///guia.db"),
    ],
)
def test_database_url_uses_installed_postgres_driver(source, expected):
    assert normalize_database_url(source) == expected
