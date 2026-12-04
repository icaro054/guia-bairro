import os
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def normalize_database_url(database_url, sslmode=None):
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)

    if sslmode and database_url.startswith("postgresql+psycopg://"):
        parts = urlsplit(database_url)
        query = parse_qsl(parts.query, keep_blank_values=True)
        if not any(key == "sslmode" for key, _ in query):
            query.append(("sslmode", sslmode))
            database_url = urlunsplit(parts._replace(query=urlencode(query)))

    return database_url


def parse_frontend_origins(frontend_url):
    origins = tuple(
        origin.strip().rstrip("/")
        for origin in frontend_url.split(",")
        if origin.strip()
    )
    if not origins:
        raise ValueError("FRONTEND_URL deve conter uma ou mais origens explícitas.")
    for origin in origins:
        parts = urlsplit(origin)
        if (
            "*" in origin
            or parts.scheme not in {"http", "https"}
            or not parts.netloc
            or parts.path
            or parts.query
            or parts.fragment
        ):
            raise ValueError("FRONTEND_URL deve conter apenas origens HTTP(S) explícitas.")
    return origins


class Config:
    SQLALCHEMY_DATABASE_URI = normalize_database_url(
        os.getenv("DATABASE_URL", "sqlite:///guia_bairro.db"),
        os.getenv("DATABASE_SSLMODE"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
    MAX_CONTENT_LENGTH = 6 * 1024 * 1024
