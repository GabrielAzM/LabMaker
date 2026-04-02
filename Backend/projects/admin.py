"""Configuração do admin para projetos e suas interações."""

from django.contrib import admin

from .models import Project, ProjectApplication, ProjectMembership, ProjectMessage


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Admin do cadastro principal de projetos."""

    list_display = ("title", "lab", "coordinator", "status", "vacancies", "is_public")
    list_filter = ("status", "lab", "is_public")
    search_fields = ("title", "summary", "description")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(ProjectApplication)
class ProjectApplicationAdmin(admin.ModelAdmin):
    """Admin das candidaturas submetidas aos projetos."""

    list_display = ("project", "applicant", "status", "reviewed_by", "created_at")
    list_filter = ("status", "project__lab")
    search_fields = ("project__title", "applicant__full_name")


@admin.register(ProjectMembership)
class ProjectMembershipAdmin(admin.ModelAdmin):
    """Admin para composição das equipes de projeto."""

    list_display = ("project", "user", "role_title", "status", "joined_at")
    list_filter = ("status", "project__lab")
    search_fields = ("project__title", "user__full_name")


@admin.register(ProjectMessage)
class ProjectMessageAdmin(admin.ModelAdmin):
    """Admin do mural interno de mensagens dos projetos."""

    list_display = ("project", "author", "created_at")
    search_fields = ("project__title", "author__full_name", "body")
