"""Executa a preparação básica do projeto para ambiente local."""

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANAGE = ROOT / "Backend" / "manage.py"


def executar_comando_manage(*args):
    """Centraliza a execução de comandos do Django a partir da raiz do projeto."""

    subprocess.run([sys.executable, str(MANAGE), *args], cwd=ROOT / "Backend", check=True)


if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    executar_comando_manage("migrate")
    executar_comando_manage("collectstatic", "--noinput")
    executar_comando_manage("bootstrap_labmaker", "--with-demo-content")
