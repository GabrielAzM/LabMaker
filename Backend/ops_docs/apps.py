"""Configuração do app de documentação operacional."""

from django.apps import AppConfig


class OpsDocsConfig(AppConfig):
    """Identifica o módulo que rastreia e exibe a documentação gerada."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "ops_docs"
    verbose_name = "Documentação Operacional"
