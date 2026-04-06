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
        self.teacher = User.objects.create_user(
            username="professorproj",
            password="senha-forte-123",
            email="professorproj@example.com",
            full_name="Professor de Projeto",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(
            user=self.teacher,
            role=PlatformRole.TEACHER,
            lab=self.lab,
        )
        self.student = User.objects.create_user(
            username="aluno",
            password="senha-forte-123",
            email="aluno@example.com",
            full_name="Aluno Potencial",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(
            user=self.student,
            role=PlatformRole.STUDENT,
            lab=self.lab,
        )
        self.project = Project.objects.create(
            lab=self.lab,
            coordinator=self.teacher,
            title="Projeto de Documentação",
            slug="projeto-documentacao",
            summary="Resumo",
            description="Descrição",
            status=ProjectStatus.OPEN,
            vacancies=5,
            is_public=True,
        )

    def test_project_application_and_approval(self):
        self.client.force_login(self.student)
        response = self.client.post(
            reverse("projects:candidatar", args=[self.project.slug]),
            {"motivation": "Quero contribuir com documentação e fluxo."},
        )
        self.assertRedirects(response, reverse("projects:detalhe", args=[self.project.slug]))

        application = ProjectApplication.objects.get(project=self.project, applicant=self.student)
        self.assertEqual(application.status, ApplicationStatus.PENDING)

        self.client.force_login(self.teacher)
        self.client.post(
            reverse("projects:avaliar-candidatura", args=[application.pk]),
            {"action": "approve", "notes": "Aprovado para a equipe."},
        )

        application.refresh_from_db()
        self.assertEqual(application.status, ApplicationStatus.APPROVED)
        self.assertTrue(
            ProjectMembership.objects.filter(project=self.project, user=self.student).exists()
        )
