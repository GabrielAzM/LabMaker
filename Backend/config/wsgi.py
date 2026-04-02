"""Configuração WSGI usada por servidores que executam a aplicação em modo síncrono."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()
