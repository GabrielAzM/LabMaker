"""Configuração do admin para o módulo acadêmico."""

from django.contrib import admin

from .models import AttendanceRecord, Certificate, ClassGroup, Enrollment, Formation, Session, Track


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    """Admin para trilhas formativas."""

    list_display = ("title", "lab", "is_published")
    list_filter = ("is_published", "lab")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    """Admin para formações ligadas a trilhas e laboratórios."""

    list_display = ("title", "lab", "track", "workload_hours", "is_published")
    list_filter = ("lab", "track", "is_published", "is_featured")
    search_fields = ("title", "summary", "description")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(ClassGroup)
class ClassGroupAdmin(admin.ModelAdmin):
    """Admin para turmas com foco em agenda e capacidade."""

    list_display = (
        "cohort_name",
        "code",
        "formation",
        "lab",
        "starts_at",
        "status",
        "enrollment_limit",
    )
    list_filter = ("status", "lab", "formation")
    search_fields = ("cohort_name", "code")


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    """Admin para encontros individuais dentro de cada turma."""

    list_display = ("title", "class_group", "starts_at", "ends_at", "location")
    list_filter = ("class_group__lab",)
    search_fields = ("title", "summary", "location")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    """Admin para inscrições de participantes em turmas."""

    list_display = ("user", "class_group", "status", "enrolled_at")
    list_filter = ("status", "class_group__lab")
    search_fields = ("user__full_name", "class_group__cohort_name", "class_group__code")


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    """Admin para registros de presença por sessão."""

    list_display = ("enrollment", "session", "status", "marked_by", "marked_at")
    list_filter = ("status", "session__class_group__lab")


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    """Admin para certificados emitidos localmente."""

    list_display = ("enrollment", "workload_hours", "issued_by", "issued_at")
    search_fields = ("enrollment__user__full_name", "verification_code")
