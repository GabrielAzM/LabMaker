"""Configuração do app de laboratórios."""

from django.apps import AppConfig


class LabsConfig(AppConfig):
    """Identifica o módulo do catálogo de laboratórios."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "labs"
    verbose_name = "Laboratórios"
