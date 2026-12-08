from os import getenv
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def database_url(*, for_migrations: bool = False) -> URL:
    raw = getenv("DATABASE_DIRECT_URL") if for_migrations else None
    raw = raw or getenv("DATABASE_URL")
    if not raw:
        raise RuntimeError("Set DATABASE_URL to your PostgreSQL connection string.")
    try:
        url = make_url(raw)
    except (ArgumentError, ValueError):
        raise RuntimeError("DATABASE_URL must be a valid PostgreSQL connection string.") from None

    if url.drivername in {"postgres", "postgresql"}:
        url = url.set(drivername="postgresql+psycopg2")
    if url.get_backend_name() == "postgresql" and (url.host or "").endswith(".neon.tech"):
        if url.query.get("sslmode") not in {"require", "verify-ca", "verify-full"}:
            url = url.update_query_dict({"sslmode": "require"})
    return url


def make_engine(url: URL):
    options = {"pool_pre_ping": True, "hide_parameters": True}
    if url.get_backend_name() == "postgresql":
        options.update(pool_size=3, max_overflow=2, pool_recycle=300,
                       connect_args={"connect_timeout": 8})
    return create_engine(url, **options)


engine = make_engine(database_url()) if getenv("DATABASE_URL") else None
SessionLocal = sessionmaker(autoflush=False, expire_on_commit=False, bind=engine)
Base = declarative_base()
