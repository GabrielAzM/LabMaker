"""Views do módulo de projetos, candidaturas e comunicação interna."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import FormularioCandidaturaProjeto, FormularioMensagemProjeto
from .models import (
    ApplicationStatus,
    MembershipStatus,
    Project,
    ProjectApplication,
    ProjectMembership,
    ProjectMessage,
    ProjectStatus,
)


@login_required
def lista_projetos_view(request):
    """Mostra a lista de projetos acessível a usuários autenticados."""

    projects = Project.objects.select_related("lab", "coordinator")
    return render(request, "pages/private/projects/list.html", {"projects": projects})


@login_required
def detalhe_projeto_view(request, slug):
    """Consolida os dados do projeto, equipe, candidaturas e mural interno."""

    project = get_object_or_404(
        Project.objects.select_related("lab", "coordinator"),
        slug=slug,
    )
    if not project.is_public and not request.user.can_manage_projects(lab=project.lab):
        messages.error(request, "Este projeto não está disponível para o seu perfil.")
        return redirect("projects:lista")

    can_manage = (
        request.user == project.coordinator
        or request.user.can_manage_projects(lab=project.lab)
    )
    membership = project.memberships.filter(user=request.user).first()
    application = project.applications.filter(applicant=request.user).first()

    context = {
        "project": project,
        "can_manage": can_manage,
        "membership": membership,
        "application": application,
        "application_form": FormularioCandidaturaProjeto(),
        "message_form": FormularioMensagemProjeto(),
        "applications": project.applications.select_related("applicant"),
        "memberships": project.memberships.select_related("user"),
        "project_messages": project.messages.select_related("author"),
    }
    return render(request, "pages/private/projects/detail.html", context)


@login_required
@require_POST
def candidatar_view(request, slug):
    """Registra a candidatura de um usuário aprovado em projeto aberto."""

    project = get_object_or_404(Project.objects.select_related("lab"), slug=slug)
    if not request.user.is_approved:
        messages.warning(
            request,
            "Seu cadastro precisa ser aprovado antes de participar de projetos.",
        )
        return redirect("projects:detalhe", slug=slug)

    if project.status != ProjectStatus.OPEN:
        messages.error(request, "Este projeto não está recebendo candidaturas no momento.")
        return redirect("projects:detalhe", slug=slug)

    if project.memberships.filter(user=request.user).exists():
        messages.info(request, "Você já faz parte deste projeto.")
        return redirect("projects:detalhe", slug=slug)

    form = FormularioCandidaturaProjeto(request.POST)
    if form.is_valid():
        application, created = ProjectApplication.objects.get_or_create(
            project=project,
            applicant=request.user,
            defaults={"motivation": form.cleaned_data["motivation"]},
        )
        if created:
            messages.success(request, "Candidatura enviada com sucesso.")
        else:
            messages.info(request, "Você já possui uma candidatura registrada.")
    else:
        messages.error(request, "Revise os dados da candidatura.")

    return redirect("projects:detalhe", slug=slug)


@login_required
@require_POST
def avaliar_candidatura_view(request, pk):
    """Permite à coordenação aprovar ou rejeitar candidaturas de projeto."""

    application = get_object_or_404(
        ProjectApplication.objects.select_related("project", "project__lab", "applicant"),
        pk=pk,
    )
    project = application.project
    if not (
        request.user == project.coordinator
        or request.user.can_manage_projects(lab=project.lab)
    ):
        messages.error(request, "Você não pode revisar candidaturas deste projeto.")
        return redirect("projects:detalhe", slug=project.slug)

    action = request.POST.get("action")
    notes = request.POST.get("notes", "").strip()
    if action == "approve":
        if project.active_member_count >= project.vacancies:
            messages.error(request, "O projeto já atingiu o limite de vagas ativas.")
            return redirect("projects:detalhe", slug=project.slug)
        application.status = ApplicationStatus.APPROVED
        ProjectMembership.objects.get_or_create(
            project=project,
            user=application.applicant,
            defaults={"role_title": "Membro", "status": MembershipStatus.ACTIVE},
        )
        messages.success(request, "Candidatura aprovada e membro adicionado ao projeto.")
    elif action == "reject":
        application.status = ApplicationStatus.REJECTED
        messages.warning(request, "Candidatura rejeitada.")
    else:
        messages.error(request, "Ação inválida.")
        return redirect("projects:detalhe", slug=project.slug)

    application.review_notes = notes
    application.reviewed_by = request.user
    application.reviewed_at = timezone.now()
    application.save()
    return redirect("projects:detalhe", slug=project.slug)


@login_required
@require_POST
def publicar_mensagem_view(request, slug):
    """Publica uma mensagem interna no mural do projeto."""

    project = get_object_or_404(Project.objects.select_related("lab"), slug=slug)
    can_participate = (
        project.memberships.filter(user=request.user, status=MembershipStatus.ACTIVE).exists()
        or request.user == project.coordinator
        or request.user.can_manage_projects(lab=project.lab)
    )
    if not can_participate:
        messages.error(request, "Somente membros do projeto podem publicar mensagens internas.")
        return redirect("projects:detalhe", slug=slug)

    form = FormularioMensagemProjeto(request.POST)
    if form.is_valid():
        ProjectMessage.objects.create(
            project=project,
            author=request.user,
            body=form.cleaned_data["body"],
        )
        messages.success(request, "Atualização registrada no mural interno do projeto.")
    else:
        messages.error(request, "Mensagem inválida.")
    return redirect("projects:detalhe", slug=slug)
