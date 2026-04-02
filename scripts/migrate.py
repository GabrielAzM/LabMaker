"""Aplica migrações e atualiza os arquivos estáticos coletados."""

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANAGE = ROOT / "Backend" / "manage.py"


if __name__ == "__main__":
    subprocess.run([sys.executable, str(MANAGE), "migrate"], cwd=ROOT / "Backend", check=True)
    subprocess.run(
        [sys.executable, str(MANAGE), "collectstatic", "--noinput"],
        cwd=ROOT / "Backend",
        check=True,
    )
