"""Testes do fluxo de aprovação e atribuição de papéis."""

from django.test import TestCase
from django.urls import reverse

from accounts.models import ApprovalRequest, ApprovalStatus, PlatformRole, RoleAssignment, User
from labs.models import Lab


class TestesFluxoDeAprovacao(TestCase):
    """Verifica o comportamento da fila de aprovação por escopo de laboratório."""

    def setUp(self):
        self.lab_a = Lab.objects.create(
            name="Lab A",
            slug="lab-a",
            region="Brasília",
            summary="Resumo",
            description="Descrição",
            location="DF",
        )
        self.lab_b = Lab.objects.create(
            name="Lab B",
            slug="lab-b",
            region="Ceilândia",
            summary="Resumo",
            description="Descrição",
            location="DF",
        )
        self.teacher = User.objects.create_user(
            username="professor",
            password="senha-forte-123",
            email="professor@example.com",
            full_name="Professor A",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(
            user=self.teacher,
            role=PlatformRole.TEACHER,
            lab=self.lab_a,
        )

    def test_teacher_approves_request_in_scope(self):
        student = User.objects.create_user(
            username="aluno",
            password="senha-forte-123",
            email="aluno@example.com",
            full_name="Aluno",
        )
        approval_request = ApprovalRequest.objects.create(
            user=student,
            requested_role=PlatformRole.STUDENT,
            requested_lab=self.lab_a,
            motivation="Quero participar do laboratório.",
        )

        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("accounts:processar-aprovacao", args=[approval_request.pk]),
            {"action": "approve", "notes": "Acesso liberado."},
        )

        self.assertRedirects(response, reverse("accounts:fila-aprovacoes"))
        approval_request.refresh_from_db()
        student.refresh_from_db()
        self.assertEqual(approval_request.status, ApprovalStatus.APPROVED)
        self.assertEqual(student.approval_status, ApprovalStatus.APPROVED)
        self.assertTrue(
            RoleAssignment.objects.filter(
                user=student,
                role=PlatformRole.STUDENT,
                lab=self.lab_a,
            ).exists()
        )

    def test_teacher_cannot_approve_other_lab_request(self):
        student = User.objects.create_user(
            username="outro",
            password="senha-forte-123",
            email="outro@example.com",
            full_name="Aluno B",
        )
        approval_request = ApprovalRequest.objects.create(
            user=student,
            requested_role=PlatformRole.STUDENT,
            requested_lab=self.lab_b,
            motivation="Quero participar de outro laboratório.",
        )

        self.client.force_login(self.teacher)
        self.client.post(
            reverse("accounts:processar-aprovacao", args=[approval_request.pk]),
            {"action": "approve", "notes": "Tentativa fora do escopo."},
        )

        approval_request.refresh_from_db()
        self.assertEqual(approval_request.status, ApprovalStatus.PENDING)
