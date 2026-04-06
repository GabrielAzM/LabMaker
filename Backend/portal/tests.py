"""Testes do Espaco Aberto e da gestao de conteudos publicos."""

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import ApprovalStatus, PlatformRole, RoleAssignment, User
from labs.models import Lab

from .models import Announcement, AnnouncementCategory


class TestesDoEspacoAberto(TestCase):
    """Garante acesso publico e CRUD interno de conteudos."""

    def setUp(self):
        self.lab = Lab.objects.create(
            name="Lab Centro",
            slug="lab-centro",
            region="Brasilia",
            summary="Resumo",
            description="Descricao",
            location="DF",
        )
        self.announcement = Announcement.objects.create(
            lab=self.lab,
            title="Conteudo inicial",
            slug="conteudo-inicial",
            summary="Resumo do conteudo",
            body="Texto completo do conteudo",
            category=AnnouncementCategory.NEWS,
            is_published=True,
            is_featured=True,
            published_at=timezone.now(),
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

    def test_guest_can_access_open_space_and_content(self):
        response = self.client.get(reverse("portal:espaco-aberto"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Espaço Aberto")

        response = self.client.get(reverse("portal:lista-conteudos"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.announcement.title)

        response = self.client.get(reverse("portal:detalhe-conteudo", args=[self.announcement.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.announcement.body)

    def test_teacher_can_create_edit_and_delete_content_in_scope(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("portal:gestao-criar-conteudo"),
            {
                "title": "Novo conteudo",
                "slug": "",
                "lab": self.lab.pk,
                "category": AnnouncementCategory.NEWS,
                "summary": "Resumo novo",
                "body": "Corpo novo",
                "is_published": "on",
                "is_featured": "",
                "published_at": timezone.localtime(timezone.now()).strftime("%Y-%m-%dT%H:%M"),
            },
        )
        self.assertRedirects(response, reverse("portal:gestao-conteudos"))

        created = Announcement.objects.get(title="Novo conteudo")
        response = self.client.post(
            reverse("portal:gestao-editar-conteudo", args=[created.slug]),
            {
                "title": "Novo conteudo",
                "slug": created.slug,
                "lab": self.lab.pk,
                "category": AnnouncementCategory.PUBLIC_CALL,
                "summary": "Resumo atualizado",
                "body": "Corpo atualizado",
                "is_published": "on",
                "is_featured": "on",
                "published_at": timezone.localtime(timezone.now()).strftime("%Y-%m-%dT%H:%M"),
            },
        )
        self.assertRedirects(response, reverse("portal:gestao-conteudos"))

        created.refresh_from_db()
        self.assertEqual(created.summary, "Resumo atualizado")
        self.assertEqual(created.category, AnnouncementCategory.PUBLIC_CALL)

        response = self.client.post(
            reverse("portal:gestao-remover-conteudo", args=[created.slug])
        )
        self.assertRedirects(response, reverse("portal:gestao-conteudos"))
        self.assertFalse(Announcement.objects.filter(pk=created.pk).exists())

    def test_student_cannot_access_content_management(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("portal:gestao-conteudos"))
        self.assertRedirects(response, reverse("core:painel"))

    def test_admin_can_create_global_content(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("portal:gestao-criar-conteudo"),
            {
                "title": "Conteudo global",
                "slug": "",
                "lab": "",
                "category": AnnouncementCategory.NOTICE,
                "summary": "Resumo global",
                "body": "Corpo global",
                "is_published": "on",
                "is_featured": "on",
                "published_at": timezone.localtime(timezone.now()).strftime("%Y-%m-%dT%H:%M"),
            },
        )
        self.assertRedirects(response, reverse("portal:gestao-conteudos"))
        self.assertTrue(Announcement.objects.filter(title="Conteudo global", lab__isnull=True).exists())
