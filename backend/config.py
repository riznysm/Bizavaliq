import os
from pathlib import Path
from urllib.parse import urlsplit


PRODUCTION = os.getenv("BIZAVALIQ_ENV", "development") == "production"
DEMO_MODE = os.getenv("BIZAVALIQ_DEMO_MODE", "").lower() == "true"
DEMO_ACCOUNT_LIMIT = 100
DEMO_DATASET_LIMIT = 4
DEMO_PRODUCT_LIMIT = 500

LOCAL_ORIGINS = {
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
}


class DemoCapacityError(Exception):
    """A public demo limit was reached."""


def trusted_origins():
    configured = os.getenv("BIZAVALIQ_TRUSTED_ORIGINS", "")
    if not configured.strip() and not PRODUCTION:
        return sorted(LOCAL_ORIGINS)

    origins = {value.strip() for value in configured.split(",") if value.strip()}
    for origin in origins:
        parsed = urlsplit(origin)
        schemes = {"https"} if PRODUCTION else {"http", "https"}
        if (
            parsed.scheme not in schemes
            or not parsed.hostname
            or parsed.username is not None
            or origin != f"{parsed.scheme}://{parsed.netloc}"
        ):
            raise ValueError("Configure trusted origins as bare HTTP(S) origins.")
    if not origins:
        raise ValueError("At least one trusted HTTPS origin is required in production.")
    return sorted(origins)


def frontend_directory():
    configured = os.getenv("BIZAVALIQ_FRONTEND_DIR", "")
    if not configured:
        return None

    directory = Path(configured).resolve()
    if not (directory / "index.html").is_file():
        raise ValueError("BIZAVALIQ_FRONTEND_DIR must contain a frontend build.")
    return directory
