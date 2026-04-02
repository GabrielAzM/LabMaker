"""Views do núcleo acadêmico: formações, turmas, presença e certificados."""

from io import BytesIO

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from .models import (
    AttendanceRecord,
    AttendanceStatus,
    Certificate,
    ClassGroup,
    ClassStatus,
    Enrollment,
    EnrollmentStatus,
    Formation,
    Session,
    Track,
)


@login_required
def inicio_academico_view(request):
    """Exibe a visão geral do ambiente acadêmico para usuários autenticados."""

    context = {
        "tracks": Track.objects.filter(is_published=True),
        "formations": Formation.objects.filter(is_published=True),
        "upcoming_sessions": Session.objects.select_related(
            "class_group",
            "class_group__lab",
            "class_group__formation",
        ).filter(starts_at__gte=timezone.now())[:10],
    }
    return render(request, "pages/private/academic/index.html", context)


@login_required
def detalhe_formacao_view(request, slug):
    """Mostra uma formação e suas turmas ordenadas por início."""

    formation = get_object_or_404(Formation, slug=slug, is_published=True)
    return render(
        request,
        "pages/private/academic/formation_detail.html",
        {"formation": formation, "class_groups": formation.class_groups.order_by("starts_at")},
    )


@login_required
def detalhe_turma_view(request, pk):
    """Apresenta a turma, a inscrição da pessoa e os controles de gestão cabíveis."""

    class_group = get_object_or_404(
        ClassGroup.objects.select_related("formation", "lab"),
        pk=pk,
    )
    enrollment = Enrollment.objects.filter(
        user=request.user,
        class_group=class_group,
    ).first()

    context = {
        "class_group": class_group,
        "enrollment": enrollment,
        "can_manage": request.user.can_manage_academic(lab=class_group.lab),
        "roster": class_group.enrollments.select_related("user"),
    }
    return render(request, "pages/private/academic/class_detail.html", context)


@login_required
@require_POST
def inscrever_view(request, pk):
    """Cria uma inscrição confirmada ou em lista de espera conforme a capacidade."""

    class_group = get_object_or_404(ClassGroup.objects.select_related("lab"), pk=pk)
    if not request.user.is_approved:
        messages.warning(
            request,
            "Seu cadastro ainda não foi aprovado para acessar inscrições acadêmicas.",
        )
        return redirect("academic:detalhe-turma", pk=pk)

    if class_group.status not in [ClassStatus.OPEN, ClassStatus.ONGOING]:
        messages.error(request, "Esta turma não está aceitando inscrições no momento.")
        return redirect("academic:detalhe-turma", pk=pk)

    enrollment = Enrollment.objects.filter(user=request.user, class_group=class_group).first()
    if enrollment:
        messages.info(request, "Você já possui uma inscrição vinculada a esta turma.")
        return redirect("academic:detalhe-turma", pk=pk)

    status = EnrollmentStatus.CONFIRMED
    if not class_group.has_available_seats:
        if class_group.waiting_list_enabled:
            status = EnrollmentStatus.WAITING_LIST
        else:
            messages.error(request, "As vagas desta turma já foram preenchidas.")
            return redirect("academic:detalhe-turma", pk=pk)

    Enrollment.objects.create(
        user=request.user,
        class_group=class_group,
        status=status,
    )
    messages.success(
        request,
        "Inscrição registrada com sucesso."
        if status == EnrollmentStatus.CONFIRMED
        else "Turma lotada. Sua inscrição entrou na lista de espera.",
    )
    return redirect("academic:minhas-inscricoes")


@login_required
def minhas_inscricoes_view(request):
    """Lista as inscrições do usuário aprovado com foco em acompanhamento pessoal."""

    if not request.user.is_approved:
        messages.warning(
            request,
            "A área de inscrições fica disponível após a aprovação do seu cadastro.",
        )
        return redirect("core:painel")

    enrollments = request.user.enrollments.select_related(
        "class_group",
        "class_group__formation",
        "class_group__lab",
    )
    return render(
        request,
        "pages/private/academic/my_enrollments.html",
        {"enrollments": enrollments},
    )


@login_required
def gerenciar_presenca_view(request, pk):
    """Permite registrar presença por sessão para participantes confirmados."""

    class_group = get_object_or_404(
        ClassGroup.objects.select_related("lab", "formation"),
        pk=pk,
    )
    if not request.user.can_manage_academic(lab=class_group.lab):
        messages.error(request, "Você não pode registrar presenças nesta turma.")
        return redirect("academic:detalhe-turma", pk=pk)

    sessions = class_group.sessions.all()
    selected_session = sessions.filter(pk=request.GET.get("session")).first() or sessions.first()
    enrollments = class_group.enrollments.filter(
        status__in=[EnrollmentStatus.CONFIRMED, EnrollmentStatus.COMPLETED]
    ).select_related("user")

    if request.method == "POST":
        selected_session = get_object_or_404(sessions, pk=request.POST.get("session_id"))
        for enrollment in enrollments:
            raw_status = request.POST.get(f"attendance_{enrollment.pk}")
            if raw_status not in AttendanceStatus.values:
                continue
            AttendanceRecord.objects.update_or_create(
                enrollment=enrollment,
                session=selected_session,
                defaults={
                    "status": raw_status,
                    "marked_by": request.user,
                    "notes": request.POST.get(f"notes_{enrollment.pk}", "").strip(),
                },
            )
        messages.success(request, "Presença registrada com sucesso.")
        return redirect(f"{class_group.get_absolute_url()}presenca/?session={selected_session.pk}")

    attendance_map = {
        record.enrollment_id: record
        for record in AttendanceRecord.objects.filter(session=selected_session)
    } if selected_session else {}
    attendance_rows = [
        {"enrollment": enrollment, "record": attendance_map.get(enrollment.pk)}
        for enrollment in enrollments
    ]

    return render(
        request,
        "pages/private/academic/attendance.html",
        {
            "class_group": class_group,
            "sessions": sessions,
            "selected_session": selected_session,
            "enrollments": enrollments,
            "attendance_rows": attendance_rows,
            "attendance_choices": AttendanceStatus.choices,
        },
    )


def _montar_pdf_certificado(certificado):
    """Gera o PDF do certificado inteiramente no servidor, sem serviços externos."""

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    pdf.setTitle("Certificado LabMaker")
    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawCentredString(width / 2, height - 100, "Certificado de Participação")

    pdf.setFont("Helvetica", 12)
    pdf.drawCentredString(
        width / 2,
        height - 160,
        "Ecosistema-LabMaker | Plataforma livre de formação e gestão maker",
    )

    enrollment = certificado.enrollment
    formation = enrollment.class_group.formation
    lab = enrollment.class_group.lab

    pdf.setFont("Helvetica", 14)
    pdf.drawString(72, height - 230, f"Participante: {enrollment.user.full_name}")
    pdf.drawString(72, height - 260, f"Formação: {formation.title}")
    pdf.drawString(72, height - 290, f"Turma: {enrollment.class_group.cohort_name}")
    pdf.drawString(72, height - 320, f"Laboratório: {lab.name}")
    pdf.drawString(72, height - 350, f"Carga horária: {certificado.workload_hours} horas")
    pdf.drawString(72, height - 380, f"Emitido em: {certificado.issued_at:%d/%m/%Y %H:%M}")
    pdf.drawString(72, height - 410, f"Código de verificação: {certificado.verification_code}")

    pdf.setFont("Helvetica-Oblique", 10)
    pdf.drawString(
        72,
        80,
        "Documento emitido localmente pelo Ecosistema-LabMaker sem dependência de serviços externos.",
    )
    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return buffer


def _obter_ou_criar_certificado(enrollment, emissor):
    """Garante que cada inscrição possua no máximo um certificado emitido."""

    certificate, created = Certificate.objects.get_or_create(
        enrollment=enrollment,
        defaults={
            "issued_by": emissor,
            "workload_hours": enrollment.class_group.formation.workload_hours,
        },
    )
    if created:
        enrollment.status = EnrollmentStatus.COMPLETED
        enrollment.save(update_fields=["status"])
    return certificate


@login_required
def baixar_certificado_view(request, enrollment_pk):
    """Libera o certificado ao inscrito ou à equipe gestora autorizada."""

    enrollment = get_object_or_404(
        Enrollment.objects.select_related(
            "user",
            "class_group",
            "class_group__formation",
            "class_group__lab",
        ),
        pk=enrollment_pk,
    )
    if enrollment.user != request.user and not request.user.can_manage_academic(
        lab=enrollment.class_group.lab
    ):
        messages.error(request, "Você não pode acessar este certificado.")
        return redirect("academic:minhas-inscricoes")

    has_attendance = enrollment.attendance_records.filter(
        status__in=[AttendanceStatus.PRESENT, AttendanceStatus.JUSTIFIED]
    ).exists()
    if not has_attendance:
        messages.warning(
            request,
            "O certificado só é liberado após o registro de participação.",
        )
        return redirect("academic:detalhe-turma", pk=enrollment.class_group_id)

    certificate = _obter_ou_criar_certificado(enrollment, emissor=request.user)
    buffer = _montar_pdf_certificado(certificate)
    filename = f"certificado-{enrollment.class_group.code}-{enrollment.user.username}.pdf"
    return FileResponse(buffer, as_attachment=True, filename=filename)
