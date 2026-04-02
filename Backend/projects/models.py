"""Modelos do módulo de projetos, candidaturas, equipe e mensagens internas."""

from django.conf import settings
from django.db import models
from django.urls import reverse


class ProjectStatus(models.TextChoices):
    """Estados possíveis para o ciclo de vida de um projeto."""

    DRAFT = "rascunho", "Rascunho"
    OPEN = "aberto", "Aberto"
    IN_PROGRESS = "em_andamento", "Em andamento"
    COMPLETED = "concluido", "Concluído"
    CLOSED = "encerrado", "Encerrado"


class ApplicationStatus(models.TextChoices):
    """Resultados possíveis para uma candidatura."""

    PENDING = "pendente", "Pendente"
    APPROVED = "aprovada", "Aprovada"
    REJECTED = "rejeitada", "Rejeitada"


class MembershipStatus(models.TextChoices):
    """Situações possíveis para um membro dentro da equipe."""

    ACTIVE = "ativo", "Ativo"
    INACTIVE = "inativo", "Inativo"


class Project(models.Model):
    """Projeto colaborativo ofertado por um laboratório maker."""

    lab = models.ForeignKey(
        "labs.Lab",
        verbose_name="laboratório",
        on_delete=models.CASCADE,
        related_name="projects",
    )
    coordinator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="responsável",
        on_delete=models.CASCADE,
        related_name="coordinated_projects",
    )
    title = models.CharField("título", max_length=180)
    slug = models.SlugField("slug", max_length=200, unique=True)
    summary = models.CharField("resumo", max_length=255)
    description = models.TextField("descrição")
    communication_guidelines = models.TextField("orientações de comunicação", blank=True)
    status = models.CharField(
        "status",
        max_length=20,
        choices=ProjectStatus.choices,
        default=ProjectStatus.DRAFT,
    )
    vacancies = models.PositiveIntegerField("vagas", default=6)
    starts_at = models.DateField("início", null=True, blank=True)
    ends_at = models.DateField("fim", null=True, blank=True)
    is_public = models.BooleanField("visível no portal", default=True)
    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ("title",)
        verbose_name = "projeto"
        verbose_name_plural = "projetos"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """Fornece a rota canônica de detalhe do projeto."""

        return reverse("projects:detalhe", kwargs={"slug": self.slug})

    @property
    def active_member_count(self):
        """Conta somente membros ativos para controlar o limite de vagas."""

        return self.memberships.filter(status=MembershipStatus.ACTIVE).count()


class ProjectApplication(models.Model):
    """Candidatura de um usuário a uma vaga dentro de um projeto."""

    project = models.ForeignKey(
        Project,
        verbose_name="projeto",
        on_delete=models.CASCADE,
        related_name="applications",
    )
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="candidato",
        on_delete=models.CASCADE,
        related_name="project_applications",
    )
    motivation = models.TextField("motivação")
    status = models.CharField(
        "status",
        max_length=20,
        choices=ApplicationStatus.choices,
        default=ApplicationStatus.PENDING,
    )
    review_notes = models.TextField("observações", blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="avaliado por",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_project_applications",
    )
    reviewed_at = models.DateTimeField("avaliado em", null=True, blank=True)
    created_at = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        ordering = ("status", "-created_at")
        constraints = [
            models.UniqueConstraint(
                fields=["project", "applicant"],
                name="unique_project_application",
            )
        ]
        verbose_name = "candidatura"
        verbose_name_plural = "candidaturas"

    def __str__(self):
        return f"{self.applicant} - {self.project}"


class ProjectMembership(models.Model):
    """Vínculo formal de uma pessoa com a equipe do projeto."""

    project = models.ForeignKey(
        Project,
        verbose_name="projeto",
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="usuário",
        on_delete=models.CASCADE,
        related_name="project_memberships",
    )
    role_title = models.CharField("papel no projeto", max_length=80, default="Membro")
    status = models.CharField(
        "status",
        max_length=20,
        choices=MembershipStatus.choices,
        default=MembershipStatus.ACTIVE,
    )
    joined_at = models.DateTimeField("entrou em", auto_now_add=True)

    class Meta:
        ordering = ("project__title", "user__full_name")
        constraints = [
            models.UniqueConstraint(
                fields=["project", "user"],
                name="unique_project_membership",
            )
        ]
        verbose_name = "membro do projeto"
        verbose_name_plural = "membros do projeto"

    def __str__(self):
        return f"{self.user} - {self.project}"


class ProjectMessage(models.Model):
    """Mensagem interna publicada no mural do projeto."""

    project = models.ForeignKey(
        Project,
        verbose_name="projeto",
        on_delete=models.CASCADE,
        related_name="messages",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="autor",
        on_delete=models.CASCADE,
        related_name="project_messages",
    )
    body = models.TextField("mensagem")
    created_at = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        ordering = ("created_at",)
        verbose_name = "mensagem de projeto"
        verbose_name_plural = "mensagens de projeto"

    def __str__(self):
        return f"{self.project} - {self.author}"
