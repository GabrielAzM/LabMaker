"""Views centrais do painel interno do sistema."""

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render
from django.utils import timezone

from portal.models import Announcement


SECOES_PAINEL = {
    "atividades": "partials/private/dashboard/activities.html",
    "publicacoes": "partials/private/dashboard/publications.html",
    "coordenacao": "partials/private/dashboard/coordination.html",
}


def _contexto_painel(request):
    """Concentra os dados reais usados pelo painel e pelos swaps via HTMX."""

    return {
        "upcoming_enrollments": request.user.enrollments.select_related(
            "class_group",
            "class_group__formation",
            "class_group__lab",
        ).filter(class_group__starts_at__gte=timezone.now())[:6],
        "project_memberships": request.user.project_memberships.select_related(
            "project",
            "project__lab",
        )[:6],
        "coordinating_projects": request.user.coordinated_projects.select_related("lab")[:6],
        "pending_approvals": request.user.approval_requests_to_review()[:8]
        if request.user.can_review_approvals()
        else [],
        "announcements": Announcement.objects.filter(is_published=True)[:5],
        "coordination_enabled": request.user.can_review_approvals(),
    }


@login_required
def painel_view(request):
    """Monta a página inicial da área autenticada."""

    context = _contexto_painel(request)
    context["secao_inicial"] = "atividades"
    return render(request, "pages/private/dashboard.html", context)


@login_required
def painel_secao_view(request, secao):
    """Entrega blocos parciais do painel para troca suave com HTMX."""

    if secao not in SECOES_PAINEL:
        raise Http404("Seção de painel inexistente.")

    contexto = _contexto_painel(request)
    if secao == "coordenacao" and not contexto["coordination_enabled"]:
        secao = "atividades"

    return render(request, SECOES_PAINEL[secao], contexto)
