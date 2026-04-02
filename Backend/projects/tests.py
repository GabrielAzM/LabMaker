"""Testes do fluxo de candidaturas e composição de equipe de projetos."""

from django.test import TestCase
from django.urls import reverse

from accounts.models import ApprovalStatus, PlatformRole, RoleAssignment, User
from labs.models import Lab

from .models import ApplicationStatus, Project, ProjectApplication, ProjectMembership, ProjectStatus


class TestesFluxoDeProjetos(TestCase):
    """Valida candidatura, aprovação e criação de vínculo de equipe."""

    def setUp(self):
        self.lab = Lab.objects.create(
            name="Lab Projetos",
            slug="lab-projetos",
            region="Taguatinga",
            summary="Resumo",
            description="Descrição",
            location="DF",
        )
        self.coordinator = User.objects.create_user(
            username="coordproj",
            password="senha-forte-123",
            email="coordproj@example.com",
            full_name="Coordenador de Projeto",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(
            user=self.coordinator,
            role=PlatformRole.LAB_COORDINATOR,
            lab=self.lab,
        )
        self.participant = User.objects.create_user(
            username="membro",
            password="senha-forte-123",
            email="membro@example.com",
            full_name="Membro Potencial",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(
            user=self.participant,
            role=PlatformRole.PARTICIPANT,
            lab=self.lab,
        )
        self.project = Project.objects.create(
            lab=self.lab,
            coordinator=self.coordinator,
            title="Projeto de Documentação",
            slug="projeto-documentacao",
            summary="Resumo",
            description="Descrição",
            status=ProjectStatus.OPEN,
            vacancies=5,
            is_public=True,
        )

    def test_project_application_and_approval(self):
        self.client.force_login(self.participant)
        response = self.client.post(
            reverse("projects:candidatar", args=[self.project.slug]),
            {"motivation": "Quero contribuir com documentação e fluxo."},
        )
        self.assertRedirects(response, reverse("projects:detalhe", args=[self.project.slug]))

        application = ProjectApplication.objects.get(project=self.project, applicant=self.participant)
        self.assertEqual(application.status, ApplicationStatus.PENDING)

        self.client.force_login(self.coordinator)
        self.client.post(
            reverse("projects:avaliar-candidatura", args=[application.pk]),
            {"action": "approve", "notes": "Aprovado para a equipe."},
        )

        application.refresh_from_db()
        self.assertEqual(application.status, ApplicationStatus.APPROVED)
        self.assertTrue(
            ProjectMembership.objects.filter(project=self.project, user=self.participant).exists()
        )
