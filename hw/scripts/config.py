from __future__ import annotations

import os


RUNNING_IN_DOCKER = os.path.exists("/.dockerenv")

POSTGRES_DEFAULTS = {
    "host": "postgres" if RUNNING_IN_DOCKER else "localhost",
    "port": "5432" if RUNNING_IN_DOCKER else "25432",
    "database": "oil_analytics",
    "user": "admin",
    "password": "admin",
}

MINIO_DEFAULTS = {
    "endpoint_url": "http://minio:9000" if RUNNING_IN_DOCKER else "http://localhost:29000",
    "access_key": "admin",
    "secret_key": "adminadmin",
    "bucket": "oil-lake",
}

POSTGRES = {
    "host": os.getenv("POSTGRES_HOST", POSTGRES_DEFAULTS["host"]),
    "port": os.getenv("POSTGRES_PORT", POSTGRES_DEFAULTS["port"]),
    "database": os.getenv("POSTGRES_DB", POSTGRES_DEFAULTS["database"]),
    "user": os.getenv("POSTGRES_USER", POSTGRES_DEFAULTS["user"]),
    "password": os.getenv("POSTGRES_PASSWORD", POSTGRES_DEFAULTS["password"]),
}

MINIO = {
    "endpoint_url": os.getenv("MINIO_ENDPOINT", MINIO_DEFAULTS["endpoint_url"]),
    "aws_access_key_id": os.getenv("MINIO_ACCESS_KEY", MINIO_DEFAULTS["access_key"]),
    "aws_secret_access_key": os.getenv("MINIO_SECRET_KEY", MINIO_DEFAULTS["secret_key"]),
    "bucket": os.getenv("MINIO_BUCKET", MINIO_DEFAULTS["bucket"]),
}


def postgres_url(driver: str = "psycopg2") -> str:
    return (
        f"postgresql+{driver}://{POSTGRES['user']}:{POSTGRES['password']}"
        f"@{POSTGRES['host']}:{POSTGRES['port']}/{POSTGRES['database']}"
    )


def s3_storage_options() -> dict:
    return {
        "key": MINIO["aws_access_key_id"],
        "secret": MINIO["aws_secret_access_key"],
        "client_kwargs": {"endpoint_url": MINIO["endpoint_url"]},
    }
