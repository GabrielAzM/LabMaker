"""Configuração do app de contas."""

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Identifica o módulo de contas dentro do projeto Django."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"
    verbose_name = "Contas"
