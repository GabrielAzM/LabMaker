"""Configuração do app central do painel interno."""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Identifica o módulo central do painel e das regras compartilhadas."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = "Núcleo"
