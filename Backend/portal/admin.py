"""Configuração do admin para publicações do portal."""

from django.contrib import admin

from .models import Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    """Admin para avisos, notícias e editais."""

    list_display = (
        "title",
        "category",
        "lab",
        "is_published",
        "is_featured",
        "published_at",
    )
    list_filter = ("category", "is_published", "is_featured", "lab")
    search_fields = ("title", "summary", "body")
    prepopulated_fields = {"slug": ("title",)}
