#!/usr/bin/env python
"""Ponto de entrada da linha de comando administrativa do Django."""

import os
import sys


def main():
    """Encaminha argumentos do terminal para o utilitário do Django."""

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Não foi possível importar o Django. Verifique se ele está instalado, "
            "se o ambiente virtual foi ativado e se o `PYTHONPATH` está correto."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
