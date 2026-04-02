"""Configuração do app acadêmico."""

from django.apps import AppConfig


class AcademicConfig(AppConfig):
    """Identifica o módulo acadêmico dentro do projeto Django."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "academic"
    verbose_name = "Acadêmico"
