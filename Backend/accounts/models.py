"""Modelos de autenticação, aprovação e papéis do Ecossistema-LabMaker."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone


class PlatformRole(models.TextChoices):
    """Papéis fixos definidos pela regra de negócio da plataforma."""

    ADMIN = "admin", "Administrador"
    TEACHER = "professor", "Professor"
    STUDENT = "aluno", "Aluno"


class ApprovalStatus(models.TextChoices):
    """Estados possíveis para uma solicitação ou conta em análise."""

    PENDING = "pendente", "Pendente"
    APPROVED = "aprovado", "Aprovado"
    REJECTED = "rejeitado", "Rejeitado"


class User(AbstractUser):
    """Usuário principal do sistema com vínculo opcional a um laboratório."""

    email = models.EmailField("e-mail", unique=True)
    full_name = models.CharField("nome completo", max_length=150)
    bio = models.TextField("bio", blank=True)
    approval_status = models.CharField(
        "situação de aprovação",
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING,
    )
    primary_lab = models.ForeignKey(
        "labs.Lab",
        verbose_name="laboratório principal",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="primary_members",
    )
    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    REQUIRED_FIELDS = ["email", "full_name"]

    class Meta:
        ordering = ("full_name", "username")
        verbose_name = "usuário"
        verbose_name_plural = "usuários"

    def __str__(self):
        return self.full_name or self.username

    def get_absolute_url(self):
        """Retorna a rota canônica do perfil para reuso em redirects e templates."""

        return reverse("accounts:perfil")

    @property
    def is_approved(self):
        """Mantém um atalho legível para verificar se o acesso já foi liberado."""

        return self.approval_status == ApprovalStatus.APPROVED

    def has_role(self, role, lab=None):
        """Resolve papéis globais e papéis vinculados a um laboratório específico."""

        if self.is_superuser:
            return True

        assignments = self.role_assignments.filter(role=role)
        if role != PlatformRole.ADMIN and self.role_assignments.filter(
            role=PlatformRole.ADMIN,
            lab__isnull=True,
        ).exists():
            return True

        if lab is not None:
            return assignments.filter(Q(lab=lab) | Q(lab__isnull=True)).exists()
        return assignments.exists()

    def can_review_approvals(self, lab=None):
        """Indica se a pessoa pode revisar solicitações de acesso."""

        return self.has_role(PlatformRole.ADMIN) or self.has_role(
            PlatformRole.TEACHER,
            lab=lab,
        )

    def can_manage_academic(self, lab=None):
        """Agrupa a regra de permissão do núcleo acadêmico em um único ponto."""

        return self.has_role(PlatformRole.ADMIN) or self.has_role(
            PlatformRole.TEACHER,
            lab=lab,
        )

    def can_manage_projects(self, lab=None):
        """Hoje o módulo de projetos segue o mesmo alcance do módulo acadêmico."""

        return self.can_manage_academic(lab=lab)

    def can_manage_open_space(self, lab=None):
        """Controla a edição do Espaço Aberto por escopo global ou por laboratório."""

        return self.has_role(PlatformRole.ADMIN) or self.has_role(
            PlatformRole.TEACHER,
            lab=lab,
        )

    def approval_requests_to_review(self):
        """Filtra solicitações pendentes respeitando o escopo do usuário atual."""

        pending = ApprovalRequest.objects.filter(status=ApprovalStatus.PENDING)
        if self.has_role(PlatformRole.ADMIN):
            return pending

        teacher_assignments = self.role_assignments.filter(role=PlatformRole.TEACHER)
        if teacher_assignments.filter(lab__isnull=True).exists():
            return pending

        lab_ids = teacher_assignments.filter(lab__isnull=False).values_list("lab_id", flat=True)
        return pending.filter(requested_lab_id__in=lab_ids)


class ApprovalRequest(models.Model):
    """Solicitação que transforma um cadastro recém-criado em acesso operacional."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="approval_request",
    )
    requested_role = models.CharField(
        "papel solicitado",
        max_length=30,
        choices=PlatformRole.choices,
        default=PlatformRole.STUDENT,
    )
    requested_lab = models.ForeignKey(
        "labs.Lab",
        verbose_name="laboratório solicitado",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approval_requests",
    )
    motivation = models.TextField("motivação")
    status = models.CharField(
        "status",
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING,
    )
    reviewed_by = models.ForeignKey(
        User,
        verbose_name="revisado por",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_approval_requests",
    )
    reviewed_at = models.DateTimeField("revisado em", null=True, blank=True)
    review_notes = models.TextField("observações da revisão", blank=True)
    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ("status", "-created_at")
        verbose_name = "solicitação de aprovação"
        verbose_name_plural = "solicitações de aprovação"

    def __str__(self):
        return f"{self.user} - {self.get_status_display()}"

    def approve(self, reviewer, notes=""):
        """Aprova a solicitação, ajusta o usuário e cria o papel solicitado."""

        self.status = ApprovalStatus.APPROVED
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.review_notes = notes
        self.user.approval_status = ApprovalStatus.APPROVED
        self.user.primary_lab = self.requested_lab or self.user.primary_lab
        self.user.save(update_fields=["approval_status", "primary_lab", "updated_at"])
        self.save()
        RoleAssignment.objects.get_or_create(
            user=self.user,
            role=self.requested_role,
            lab=self.requested_lab,
            defaults={"assigned_by": reviewer},
        )

    def reject(self, reviewer, notes=""):
        """Marca a solicitação como rejeitada sem excluir o histórico do pedido."""

        self.status = ApprovalStatus.REJECTED
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.review_notes = notes
        self.user.approval_status = ApprovalStatus.REJECTED
        self.user.save(update_fields=["approval_status", "updated_at"])
        self.save()


class RoleAssignment(models.Model):
    """Registro explícito do papel de cada usuário por laboratório ou globalmente."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="role_assignments",
    )
    role = models.CharField("papel", max_length=30, choices=PlatformRole.choices)
    lab = models.ForeignKey(
        "labs.Lab",
        verbose_name="laboratório",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="role_assignments",
    )
    assigned_by = models.ForeignKey(
        User,
        verbose_name="atribuído por",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_role_assignments",
    )
    created_at = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        ordering = ("role", "lab__name", "user__full_name")
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role", "lab"],
                name="unique_role_assignment",
            )
        ]
        verbose_name = "atribuição de papel"
        verbose_name_plural = "atribuições de papel"

    def __str__(self):
        scope = self.lab.name if self.lab else "global"
        return f"{self.user} - {self.get_role_display()} ({scope})"
