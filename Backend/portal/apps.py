"""Configuração do app do portal institucional."""

from django.apps import AppConfig


class PortalConfig(AppConfig):
    """Identifica o módulo responsável pela vitrine e publicações."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "portal"
    verbose_name = "Portal"
