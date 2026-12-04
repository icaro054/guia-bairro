import pytest

from app.config import normalize_database_url, parse_frontend_origins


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


def test_database_url_adds_sslmode_without_overriding_existing_query():
    assert normalize_database_url(
        "postgres://db.example/guia",
        sslmode="require",
    ) == "postgresql+psycopg://db.example/guia?sslmode=require"
    assert normalize_database_url(
        "postgresql://db.example/guia?sslmode=verify-full",
        sslmode="require",
    ) == "postgresql+psycopg://db.example/guia?sslmode=verify-full"


def test_frontend_origins_support_comma_separated_urls():
    assert parse_frontend_origins(
        " https://bairro.example/ , https://preview.example/// "
    ) == ("https://bairro.example", "https://preview.example")


def test_frontend_origins_reject_wildcard():
    with pytest.raises(ValueError, match="origens HTTP"):
        parse_frontend_origins("*")
    with pytest.raises(ValueError, match="origens HTTP"):
        parse_frontend_origins("https://*.example.com")
