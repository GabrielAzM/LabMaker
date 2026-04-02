"""Testes do fluxo acadêmico ponta a ponta."""

from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from academic.models import AttendanceStatus, Certificate, ClassGroup, ClassStatus, Enrollment, EnrollmentStatus, Formation, Session, Track
from accounts.models import ApprovalRequest, ApprovalStatus, PlatformRole, RoleAssignment, User
from labs.models import Lab


class TestesFluxoAcademico(TestCase):
    """Garante o fluxo de inscrição, presença e emissão de certificado."""

    def setUp(self):
        self.lab = Lab.objects.create(
            name="Lab Central",
            slug="lab-central",
            region="Brasília",
            summary="Resumo",
            description="Descrição",
            location="DF",
        )
        self.coordinator = User.objects.create_user(
            username="coord",
            password="senha-forte-123",
            email="coord@example.com",
            full_name="Coordenação",
            approval_status=ApprovalStatus.APPROVED,
        )
        RoleAssignment.objects.create(
            user=self.coordinator,
            role=PlatformRole.LAB_COORDINATOR,
            lab=self.lab,
        )
        self.participant = User.objects.create_user(
            username="participante",
            password="senha-forte-123",
            email="participante@example.com",
            full_name="Participante",
        )
        self.approval_request = ApprovalRequest.objects.create(
            user=self.participant,
            requested_role=PlatformRole.PARTICIPANT,
            requested_lab=self.lab,
            motivation="Participar da oficina.",
        )
        self.approval_request.approve(self.coordinator)
        self.track = Track.objects.create(
            lab=self.lab,
            title="Trilha Inicial",
            slug="trilha-inicial",
            summary="Resumo",
            description="Descrição",
            is_published=True,
        )
        self.formation = Formation.objects.create(
            lab=self.lab,
            track=self.track,
            title="Oficina de Prototipação",
            slug="oficina-prototipacao",
            summary="Resumo",
            description="Descrição",
            workload_hours=12,
            is_published=True,
        )
        start = timezone.now() + timedelta(days=1)
        self.class_group = ClassGroup.objects.create(
            formation=self.formation,
            lab=self.lab,
            code="TURMA-01",
            cohort_name="Turma 01",
            room="Sala 1",
            starts_at=start,
            ends_at=start + timedelta(days=7),
            enrollment_limit=20,
            waiting_list_enabled=True,
            status=ClassStatus.OPEN,
        )
        self.session = Session.objects.create(
            class_group=self.class_group,
            title="Encontro 1",
            summary="Abertura",
            starts_at=start,
            ends_at=start + timedelta(hours=2),
            location="Sala 1",
        )

    def test_full_flow_from_enrollment_to_certificate(self):
        self.client.force_login(self.participant)
        response = self.client.post(reverse("academic:inscrever", args=[self.class_group.pk]))
        self.assertRedirects(response, reverse("academic:minhas-inscricoes"))

        enrollment = Enrollment.objects.get(user=self.participant, class_group=self.class_group)
        self.assertEqual(enrollment.status, EnrollmentStatus.CONFIRMED)

        self.client.force_login(self.coordinator)
        self.client.post(
            reverse("academic:presenca", args=[self.class_group.pk]),
            {
                "session_id": self.session.pk,
                f"attendance_{enrollment.pk}": AttendanceStatus.PRESENT,
                f"notes_{enrollment.pk}": "Presença confirmada",
            },
        )

        self.client.force_login(self.participant)
        response = self.client.get(
            reverse("academic:baixar-certificado", args=[enrollment.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(Certificate.objects.filter(enrollment=enrollment).exists())
