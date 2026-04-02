"""Gera backup do banco em SQLite ou PostgreSQL, conforme o ambiente."""

import argparse
import os
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "backups"


def gerar_backup_sqlite(database_url, output):
    """Copia o arquivo SQLite para um diretório de backups."""

    parsed = urlparse(database_url)
    db_path = Path(parsed.path.lstrip("/"))
    if not db_path.is_absolute():
        db_path = ROOT / "Backend" / db_path
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(db_path, output)


def gerar_backup_postgres(database_url, output):
    """Executa `pg_dump` usando as credenciais presentes na URL do banco."""

    parsed = urlparse(database_url)
    env = os.environ.copy()
    if parsed.password:
        env["PGPASSWORD"] = parsed.password
    command = [
        "pg_dump",
        "-h",
        parsed.hostname or "db",
        "-p",
        str(parsed.port or 5432),
        "-U",
        parsed.username or "labmaker",
        "-d",
        parsed.path.lstrip("/"),
        "-f",
        str(output),
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(command, check=True, env=env)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT / "labmaker-backup.sql"))
    args = parser.parse_args()
    database_url = os.getenv("DATABASE_URL", f"sqlite:///{ROOT / 'Backend' / 'db.sqlite3'}")
    output = Path(args.output)
    if database_url.startswith("sqlite"):
        gerar_backup_sqlite(database_url, output.with_suffix(".sqlite3"))
    else:
        gerar_backup_postgres(database_url, output)
