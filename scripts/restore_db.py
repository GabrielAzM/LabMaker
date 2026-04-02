"""Restaura backups de SQLite ou PostgreSQL conforme a configuração atual."""

import argparse
import os
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]


def restaurar_sqlite(database_url, source):
    """Substitui o arquivo SQLite atual pelo backup informado."""

    parsed = urlparse(database_url)
    db_path = Path(parsed.path.lstrip("/"))
    if not db_path.is_absolute():
        db_path = ROOT / "Backend" / db_path
    db_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, db_path)


def restaurar_postgres(database_url, source):
    """Executa `psql` para restaurar um backup SQL no PostgreSQL."""

    parsed = urlparse(database_url)
    env = os.environ.copy()
    if parsed.password:
        env["PGPASSWORD"] = parsed.password
    command = [
        "psql",
        "-h",
        parsed.hostname or "db",
        "-p",
        str(parsed.port or 5432),
        "-U",
        parsed.username or "labmaker",
        "-d",
        parsed.path.lstrip("/"),
        "-f",
        str(source),
    ]
    subprocess.run(command, check=True, env=env)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    args = parser.parse_args()
    database_url = os.getenv("DATABASE_URL", f"sqlite:///{ROOT / 'Backend' / 'db.sqlite3'}")
    source = Path(args.source)
    if database_url.startswith("sqlite"):
        restaurar_sqlite(database_url, source)
    else:
        restaurar_postgres(database_url, source)
