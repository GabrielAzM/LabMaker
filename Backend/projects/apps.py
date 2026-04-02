"""Configuração do app de projetos."""

from django.apps import AppConfig


class ProjectsConfig(AppConfig):
    """Identifica o módulo de projetos colaborativos."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "projects"
    verbose_name = "Projetos"
