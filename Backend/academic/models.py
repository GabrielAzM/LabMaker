"""Modelos do ambiente acadêmico: trilhas, formações, turmas e certificados."""

import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse


class ClassStatus(models.TextChoices):
    """Estados de uma turma ao longo do ciclo acadêmico."""

    DRAFT = "rascunho", "Rascunho"
    OPEN = "aberta", "Aberta"
    ONGOING = "em_andamento", "Em andamento"
    COMPLETED = "concluida", "Concluída"


class EnrollmentStatus(models.TextChoices):
    """Situações possíveis para uma inscrição."""

    PENDING = "pendente", "Pendente"
    CONFIRMED = "confirmada", "Confirmada"
    WAITING_LIST = "lista_espera", "Lista de espera"
    CANCELLED = "cancelada", "Cancelada"
    COMPLETED = "concluida", "Concluída"


class AttendanceStatus(models.TextChoices):
    """Estados aceitos no registro de presença."""

    PRESENT = "presente", "Presente"
    ABSENT = "ausente", "Ausente"
    JUSTIFIED = "justificada", "Justificada"


class Track(models.Model):
    """Agrupa formações por eixo temático ou percurso pedagógico."""

    lab = models.ForeignKey(
        "labs.Lab",
        verbose_name="laboratório",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="tracks",
    )
    title = models.CharField("título", max_length=180)
    slug = models.SlugField("slug", max_length=200, unique=True)
    summary = models.CharField("resumo", max_length=255)
    description = models.TextField("descrição")
    is_published = models.BooleanField("publicada", default=True)

    class Meta:
        ordering = ("title",)
        verbose_name = "trilha"
        verbose_name_plural = "trilhas"

    def __str__(self):
        return self.title


class Formation(models.Model):
    """Representa uma formação ou oficina ofertada por um laboratório."""

    lab = models.ForeignKey(
        "labs.Lab",
        verbose_name="laboratório",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="formations",
    )
    track = models.ForeignKey(
        Track,
        verbose_name="trilha",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="formations",
    )
    title = models.CharField("título", max_length=180)
    slug = models.SlugField("slug", max_length=200, unique=True)
    summary = models.CharField("resumo", max_length=255)
    description = models.TextField("descrição")
    workload_hours = models.PositiveIntegerField("carga horária", default=8)
    is_featured = models.BooleanField("destaque", default=False)
    is_published = models.BooleanField("publicada", default=True)

    class Meta:
        ordering = ("title",)
        verbose_name = "formação"
        verbose_name_plural = "formações"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """Fornece a rota canônica da página de detalhe da formação."""

        return reverse("academic:detalhe-formacao", kwargs={"slug": self.slug})


class ClassGroup(models.Model):
    """Materializa uma oferta específica de uma formação em determinada data."""

    formation = models.ForeignKey(
        Formation,
        verbose_name="formação",
        on_delete=models.CASCADE,
        related_name="class_groups",
    )
    lab = models.ForeignKey(
        "labs.Lab",
        verbose_name="laboratório",
        on_delete=models.CASCADE,
        related_name="class_groups",
    )
    code = models.CharField("código", max_length=40, unique=True)
    cohort_name = models.CharField("nome da turma", max_length=180)
    room = models.CharField("espaço", max_length=120, blank=True)
    starts_at = models.DateTimeField("início")
    ends_at = models.DateTimeField("fim")
    enrollment_limit = models.PositiveIntegerField("limite de inscrições", default=20)
    waiting_list_enabled = models.BooleanField("lista de espera ativa", default=True)
    status = models.CharField(
        "status",
        max_length=20,
        choices=ClassStatus.choices,
        default=ClassStatus.DRAFT,
    )
    created_at = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        ordering = ("starts_at", "cohort_name")
        verbose_name = "turma"
        verbose_name_plural = "turmas"

    def __str__(self):
        return f"{self.cohort_name} ({self.code})"

    def get_absolute_url(self):
        """Centraliza a URL de detalhe da turma para reuso na interface."""

        return reverse("academic:detalhe-turma", kwargs={"pk": self.pk})

    @property
    def confirmed_enrollment_count(self):
        """Conta inscrições confirmadas e concluídas para calcular ocupação."""

        return self.enrollments.filter(
            status__in=[EnrollmentStatus.CONFIRMED, EnrollmentStatus.COMPLETED]
        ).count()

    @property
    def has_available_seats(self):
        """Indica se ainda existem vagas disponíveis para confirmação imediata."""

        return self.confirmed_enrollment_count < self.enrollment_limit


class Session(models.Model):
    """Representa cada encontro agendado dentro de uma turma."""

    class_group = models.ForeignKey(
        ClassGroup,
        verbose_name="turma",
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    title = models.CharField("título", max_length=180)
    summary = models.CharField("resumo", max_length=255, blank=True)
    starts_at = models.DateTimeField("início")
    ends_at = models.DateTimeField("fim")
    location = models.CharField("local", max_length=160)
    instructors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        verbose_name="instrutores",
        blank=True,
        related_name="taught_sessions",
    )

    class Meta:
        ordering = ("starts_at", "title")
        verbose_name = "sessão"
        verbose_name_plural = "sessões"

    def __str__(self):
        return f"{self.title} - {self.class_group}"


class Enrollment(models.Model):
    """Liga um participante a uma turma e registra o status da participação."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="participante",
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    class_group = models.ForeignKey(
        ClassGroup,
        verbose_name="turma",
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    status = models.CharField(
        "status",
        max_length=20,
        choices=EnrollmentStatus.choices,
        default=EnrollmentStatus.PENDING,
    )
    notes = models.TextField("observações", blank=True)
    enrolled_at = models.DateTimeField("inscrito em", auto_now_add=True)

    class Meta:
        ordering = ("-enrolled_at",)
        constraints = [
            models.UniqueConstraint(
                fields=["user", "class_group"],
                name="unique_enrollment_per_class_group",
            )
        ]
        verbose_name = "inscrição"
        verbose_name_plural = "inscrições"

    def __str__(self):
        return f"{self.user} - {self.class_group}"

    @property
    def attendance_percentage(self):
        """Calcula um percentual simples com base nos registros de presença."""

        total = self.attendance_records.count()
        if total == 0:
            return 0
        present = self.attendance_records.filter(
            status__in=[AttendanceStatus.PRESENT, AttendanceStatus.JUSTIFIED]
        ).count()
        return int((present / total) * 100)


class AttendanceRecord(models.Model):
    """Registra a presença de uma inscrição em uma sessão específica."""

    enrollment = models.ForeignKey(
        Enrollment,
        verbose_name="inscrição",
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    session = models.ForeignKey(
        Session,
        verbose_name="sessão",
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    status = models.CharField(
        "status",
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.PRESENT,
    )
    notes = models.CharField("observações", max_length=255, blank=True)
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="marcado por",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attendance_markings",
    )
    marked_at = models.DateTimeField("marcado em", auto_now=True)

    class Meta:
        ordering = ("session__starts_at", "enrollment__user__full_name")
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "session"],
                name="unique_attendance_per_session",
            )
        ]
        verbose_name = "registro de presença"
        verbose_name_plural = "registros de presença"

    def __str__(self):
        return f"{self.enrollment} - {self.session}"


class Certificate(models.Model):
    """Comprovante emitido localmente para uma inscrição concluída."""

    enrollment = models.OneToOneField(
        Enrollment,
        verbose_name="inscrição",
        on_delete=models.CASCADE,
        related_name="certificate",
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="emitido por",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="issued_certificates",
    )
    issued_at = models.DateTimeField("emitido em", auto_now_add=True)
    workload_hours = models.PositiveIntegerField("carga horária", default=0)
    verification_code = models.UUIDField(
        "código de verificação",
        default=uuid.uuid4,
        editable=False,
        unique=True,
    )

    class Meta:
        ordering = ("-issued_at",)
        verbose_name = "certificado"
        verbose_name_plural = "certificados"

    def __str__(self):
        return f"Certificado {self.enrollment}"

    def get_absolute_url(self):
        """Reaproveita a rota de download para a página canônica do certificado."""

        return reverse(
            "academic:baixar-certificado",
            kwargs={"enrollment_pk": self.enrollment_id},
        )
