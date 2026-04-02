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
        self.coordinator = User.objects.create_user(
            username="coord",
            password="senha-forte-123",
            email="coord@example.com",
            full_name="Coordenação A",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(
            user=self.coordinator,
            role=PlatformRole.LAB_COORDINATOR,
            lab=self.lab_a,
        )

    def test_coordinator_approves_request_in_scope(self):
        participant = User.objects.create_user(
            username="participante",
            password="senha-forte-123",
            email="part@example.com",
            full_name="Participante",
        )
        approval_request = ApprovalRequest.objects.create(
            user=participant,
            requested_role=PlatformRole.PARTICIPANT,
            requested_lab=self.lab_a,
            motivation="Quero participar do laboratório.",
        )

        self.client.force_login(self.coordinator)
        response = self.client.post(
            reverse("accounts:processar-aprovacao", args=[approval_request.pk]),
            {"action": "approve", "notes": "Acesso liberado."},
        )

        self.assertRedirects(response, reverse("accounts:fila-aprovacoes"))
        approval_request.refresh_from_db()
        participant.refresh_from_db()
        self.assertEqual(approval_request.status, ApprovalStatus.APPROVED)
        self.assertEqual(participant.approval_status, ApprovalStatus.APPROVED)
        self.assertTrue(
            RoleAssignment.objects.filter(
                user=participant,
                role=PlatformRole.PARTICIPANT,
                lab=self.lab_a,
            ).exists()
        )

    def test_coordinator_cannot_approve_other_lab_request(self):
        participant = User.objects.create_user(
            username="outro",
            password="senha-forte-123",
            email="outro@example.com",
            full_name="Participante B",
        )
        approval_request = ApprovalRequest.objects.create(
            user=participant,
            requested_role=PlatformRole.PARTICIPANT,
            requested_lab=self.lab_b,
            motivation="Quero participar de outro laboratório.",
        )

        self.client.force_login(self.coordinator)
        self.client.post(
            reverse("accounts:processar-aprovacao", args=[approval_request.pk]),
            {"action": "approve", "notes": "Tentativa fora do escopo."},
        )

        approval_request.refresh_from_db()
        self.assertEqual(approval_request.status, ApprovalStatus.PENDING)
