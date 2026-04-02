"""Configuração do Django Admin para usuários, papéis e aprovações."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import ApprovalRequest, RoleAssignment, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Expõe os campos operacionais adicionais do usuário no admin."""

    list_display = (
        "username",
        "full_name",
        "email",
        "approval_status",
        "primary_lab",
        "is_staff",
    )
    list_filter = ("approval_status", "is_staff", "is_superuser", "primary_lab")
    search_fields = ("username", "full_name", "email")
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "LabMaker",
            {
                "fields": (
                    "full_name",
                    "bio",
                    "approval_status",
                    "primary_lab",
                )
            },
        ),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (
            "LabMaker",
            {
                "fields": (
                    "full_name",
                    "email",
                    "approval_status",
                    "primary_lab",
                )
            },
        ),
    )


@admin.register(ApprovalRequest)
class ApprovalRequestAdmin(admin.ModelAdmin):
    """Facilita a triagem de solicitações de acesso pendentes."""

    list_display = (
        "user",
        "requested_role",
        "requested_lab",
        "status",
        "reviewed_by",
        "created_at",
    )
    list_filter = ("status", "requested_role", "requested_lab")
    search_fields = ("user__full_name", "user__username", "user__email")


@admin.register(RoleAssignment)
class RoleAssignmentAdmin(admin.ModelAdmin):
    """Organiza a matriz de papéis por laboratório ou escopo global."""

    list_display = ("user", "role", "lab", "assigned_by", "created_at")
    list_filter = ("role", "lab")
    search_fields = ("user__full_name", "user__username")
