"""Configuração do admin para laboratórios."""

from django.contrib import admin

from .models import Lab


@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    """Facilita a gestão do catálogo de laboratórios."""

    list_display = ("name", "region", "location", "is_active", "is_featured")
    list_filter = ("is_active", "is_featured", "region")
    search_fields = ("name", "region", "location", "summary")
    prepopulated_fields = {"slug": ("name",)}
