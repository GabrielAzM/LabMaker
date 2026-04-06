"""Views públicas e de gestão do catálogo de laboratórios."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from academic.models import ClassGroup, ClassStatus, Formation
from accounts.models import PlatformRole
from portal.models import Announcement
from projects.models import Project

from .forms import FormularioLaboratorio
from .models import Lab


def _laboratorios_no_escopo(user):
    """Retorna os laboratórios que a pessoa pode administrar."""

    queryset = Lab.objects.all()
    if user.has_role(PlatformRole.ADMIN):
        return queryset

    teacher_assignments = user.role_assignments.filter(role=PlatformRole.TEACHER)
    if teacher_assignments.filter(lab__isnull=True).exists():
        return queryset

    return queryset.filter(
        pk__in=teacher_assignments.filter(lab__isnull=False).values_list("lab_id", flat=True)
    ).distinct()


def _redirecionar_sem_permissao(request):
    """Padroniza a resposta quando o perfil não pode gerir laboratórios."""

    messages.error(request, "Seu perfil não possui acesso à gestão do Espaço Aberto.")
    return redirect("core:painel")


def lista_laboratorios_view(request):
    """Exibe o catálogo público de laboratórios do Espaço Aberto."""

    labs = Lab.objects.filter(is_active=True).order_by("name")
    return render(request, "pages/public/open_space/lab_list.html", {"labs": labs})


def detalhe_laboratorio_view(request, slug):
    """Apresenta a vitrine pública de um laboratório com foco em divulgação."""

    lab = get_object_or_404(Lab, slug=slug, is_active=True)
    formations = Formation.objects.filter(lab=lab, is_published=True).order_by("title")[:4]
    open_classes = ClassGroup.objects.filter(
        lab=lab,
        status__in=[ClassStatus.OPEN, ClassStatus.ONGOING],
    ).order_by("starts_at")[:4]
    public_projects = Project.objects.filter(lab=lab, is_public=True).order_by("title")[:4]
    contents = Announcement.objects.filter(lab=lab, is_published=True).select_related("lab")[:4]

    context = {
        "lab": lab,
        "formations": formations,
        "open_classes": open_classes,
        "public_projects": public_projects,
        "contents": contents,
        "formation_count": Formation.objects.filter(lab=lab, is_published=True).count(),
        "class_group_count": ClassGroup.objects.filter(lab=lab).count(),
        "project_count": Project.objects.filter(lab=lab, is_public=True).count(),
        "content_count": Announcement.objects.filter(lab=lab, is_published=True).count(),
    }
    return render(request, "pages/public/open_space/lab_detail.html", context)


@login_required
def gestao_laboratorios_view(request):
    """Lista os laboratórios disponíveis para gestão no perfil autenticado."""

    if not request.user.can_manage_open_space():
        return _redirecionar_sem_permissao(request)

    labs = _laboratorios_no_escopo(request.user).order_by("name")
    return render(
        request,
        "pages/private/labs/management_list.html",
        {
            "labs": labs,
            "can_create": request.user.has_role(PlatformRole.ADMIN),
            "can_delete": request.user.has_role(PlatformRole.ADMIN),
        },
    )


@login_required
def criar_laboratorio_view(request):
    """Permite ao administrador criar um novo laboratório público."""

    if not request.user.has_role(PlatformRole.ADMIN):
        messages.error(request, "Somente administradores podem criar novos laboratórios.")
        return redirect("labs:gestao-lista")

    form = FormularioLaboratorio(request.POST or None)
    if request.method == "POST" and form.is_valid():
        lab = form.save()
        messages.success(request, f"Laboratorio '{lab.name}' criado com sucesso.")
        return redirect("labs:gestao-lista")

    return render(
        request,
        "pages/private/management/form.html",
        {
            "form": form,
            "page_kicker": "Gestão de laboratórios",
            "page_title": "Novo laboratório",
            "page_copy": "Cadastre a unidade que ficará visível no Espaço Aberto.",
            "submit_label": "Criar laboratório",
            "back_url": "labs:gestao-lista",
        },
    )


@login_required
def editar_laboratorio_view(request, slug):
    """Atualiza os dados públicos de um laboratório dentro do escopo autorizado."""

    if not request.user.can_manage_open_space():
        return _redirecionar_sem_permissao(request)

    lab = get_object_or_404(_laboratorios_no_escopo(request.user), slug=slug)
    form = FormularioLaboratorio(request.POST or None, instance=lab)
    if request.method == "POST" and form.is_valid():
        lab = form.save()
        messages.success(request, f"Laboratorio '{lab.name}' atualizado com sucesso.")
        return redirect("labs:gestao-lista")

    return render(
        request,
        "pages/private/management/form.html",
        {
            "form": form,
            "page_kicker": "Gestão de laboratórios",
            "page_title": f"Editar {lab.name}",
            "page_copy": "Ajuste a vitrine pública da unidade sem sair da área interna.",
            "submit_label": "Salvar alterações",
            "back_url": "labs:gestao-lista",
        },
    )


@login_required
def remover_laboratorio_view(request, slug):
    """Exclui um laboratório do catálogo, operação restrita a administradores."""

    if not request.user.has_role(PlatformRole.ADMIN):
        messages.error(request, "Somente administradores podem remover laboratórios.")
        return redirect("labs:gestao-lista")

    lab = get_object_or_404(Lab, slug=slug)
    if request.method == "POST":
        nome = lab.name
        lab.delete()
        messages.success(request, f"Laboratorio '{nome}' removido com sucesso.")
        return redirect("labs:gestao-lista")

    return render(
        request,
        "pages/private/management/confirm_delete.html",
        {
            "page_kicker": "Gestão de laboratórios",
            "page_title": f"Remover {lab.name}",
            "page_copy": "Essa ação apaga o laboratório e seus vínculos públicos de forma definitiva.",
            "confirm_label": "Remover laboratório",
            "cancel_url": "labs:gestao-lista",
        },
    )
