import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def connect_to_url(url):
    options = {"connect_timeout": 5}
    if os.getenv("BIZAVALIQ_ENV") == "production":
        # Override insecure URI options. libpq uses the OS CA bundle with "system".
        options.update(
            sslmode="verify-full",
            sslrootcert=os.getenv("BIZAVALIQ_DB_SSLROOTCERT", "system"),
        )
    return psycopg.connect(url, **options)


def get_connection():
    url = os.getenv("DATABASE_URL")
    if url:
        return connect_to_url(url)

    if os.getenv("BIZAVALIQ_ENV") == "production":
        raise ValueError("DATABASE_URL is required in production.")

    password = os.getenv("DB_PASSWORD")
    if not password:
        raise ValueError("Database password is missing.")

    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=password,
        connect_timeout=5,
    )
