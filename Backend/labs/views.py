"""Views dos laboratórios com acesso restrito a usuários autenticados."""

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from academic.models import ClassGroup, Formation
from portal.models import Announcement
from projects.models import Project

from .models import Lab


@login_required
def lista_laboratorios_view(request):
    """Exibe os laboratórios ativos disponíveis no ecossistema."""

    labs = Lab.objects.filter(is_active=True)
    return render(request, "pages/private/labs/list.html", {"labs": labs})


@login_required
def detalhe_laboratorio_view(request, slug):
    """Consolida formações, turmas, projetos e anúncios de um laboratório."""

    lab = get_object_or_404(Lab, slug=slug, is_active=True)
    context = {
        "lab": lab,
        "formations": Formation.objects.filter(lab=lab, is_published=True)[:6],
        "class_groups": ClassGroup.objects.filter(lab=lab).order_by("starts_at")[:6],
        "projects": Project.objects.filter(lab=lab, is_public=True)[:6],
        "announcements": Announcement.objects.filter(
            lab=lab,
            is_published=True,
        )[:6],
    }
    return render(request, "pages/private/labs/detail.html", context)
