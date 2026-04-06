"""Testes do catalogo publico e da gestao de laboratorios."""

from django.test import TestCase
from django.urls import reverse

from accounts.models import ApprovalStatus, PlatformRole, RoleAssignment, User

from .models import Lab


class TestesDeLaboratorios(TestCase):
    """Valida a vitrine publica e o CRUD interno dos laboratorios."""

    def setUp(self):
        self.lab = Lab.objects.create(
            name="Lab Central",
            slug="lab-central",
            region="Brasilia",
            summary="Resumo inicial",
            description="Descricao completa",
            location="DF",
            contact_email="lab@example.com",
            is_active=True,
            is_featured=True,
        )
        self.admin = User.objects.create_user(
            username="admin",
            password="senha-forte-123",
            email="admin@example.com",
            full_name="Administrador",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(user=self.admin, role=PlatformRole.ADMIN)

        self.teacher = User.objects.create_user(
            username="professor",
            password="senha-forte-123",
            email="professor@example.com",
            full_name="Professor",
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
            full_name="Aluno",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(
            user=self.student,
            role=PlatformRole.STUDENT,
            lab=self.lab,
        )

    def test_guest_can_access_public_catalog(self):
        response = self.client.get(reverse("labs:lista"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.lab.name)

        response = self.client.get(reverse("labs:detalhe", args=[self.lab.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.lab.summary)

    def test_teacher_can_edit_lab_in_scope(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("labs:gestao-editar", args=[self.lab.slug]),
            {
                "name": self.lab.name,
                "slug": self.lab.slug,
                "region": "Ceilandia",
                "summary": "Resumo atualizado",
                "description": "Descricao completa atualizada",
                "location": "Novo endereco",
                "contact_email": "novo@example.com",
                "is_active": "on",
                "is_featured": "on",
            },
        )

        self.assertRedirects(response, reverse("labs:gestao-lista"))
        self.lab.refresh_from_db()
        self.assertEqual(self.lab.region, "Ceilandia")
        self.assertEqual(self.lab.summary, "Resumo atualizado")

    def test_admin_can_create_and_delete_lab(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("labs:gestao-criar"),
            {
                "name": "Lab Norte",
                "slug": "",
                "region": "Sobradinho",
                "summary": "Novo resumo",
                "description": "Nova descricao",
                "location": "Sobradinho, DF",
                "contact_email": "norte@example.com",
                "is_active": "on",
                "is_featured": "",
            },
        )
        self.assertRedirects(response, reverse("labs:gestao-lista"))

        created = Lab.objects.get(name="Lab Norte")
        response = self.client.post(reverse("labs:gestao-remover", args=[created.slug]))
        self.assertRedirects(response, reverse("labs:gestao-lista"))
        self.assertFalse(Lab.objects.filter(pk=created.pk).exists())

    def test_student_cannot_open_management(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("labs:gestao-lista"))
        self.assertRedirects(response, reverse("core:painel"))
