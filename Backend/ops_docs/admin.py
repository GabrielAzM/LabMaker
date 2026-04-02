"""Configuração do admin para snapshots da documentação."""

from django.contrib import admin

from .models import DocumentationSnapshot


@admin.register(DocumentationSnapshot)
class DocumentationSnapshotAdmin(admin.ModelAdmin):
    """Permite consultar rapidamente as últimas gerações de documentação."""

    list_display = ("generated_at", "output_path")
    search_fields = ("output_path", "notes")
