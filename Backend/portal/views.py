"""Views do portal público e das páginas institucionais."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FormularioContato
from .models import Announcement


def inicio_view(request):
    """Entrega a frente pública principal da plataforma."""

    return render(request, "pages/public/home.html")


def sobre_view(request):
    """Apresenta a proposta institucional do ecossistema em página própria."""

    return render(request, "pages/public/about.html")


def contato_view(request):
    """Recebe mensagens institucionais sem depender de serviços externos."""

    form = FormularioContato(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        send_mail(
            subject=f"[LabMaker] {data['subject']}",
            message=(
                f"Nome: {data['name']}\n"
                f"E-mail: {data['email']}\n\n"
                f"{data['message']}"
            ),
            from_email=data["email"],
            recipient_list=["contato@labmaker.local"],
            fail_silently=True,
        )
        messages.success(
            request,
            "Mensagem registrada com sucesso. Em ambiente local ela também aparece no console do servidor.",
        )
        return redirect("portal:contato")

    return render(request, "pages/public/contact.html", {"form": form})


@login_required
def lista_publicacoes_view(request):
    """Lista notícias, avisos e editais publicados no portal."""

    announcements = Announcement.objects.filter(is_published=True)
    return render(
        request,
        "pages/private/portal/announcement_list.html",
        {"announcements": announcements},
    )


@login_required
def detalhe_publicacao_view(request, slug):
    """Exibe uma publicação específica do portal."""

    announcement = get_object_or_404(
        Announcement,
        slug=slug,
        is_published=True,
    )
    return render(
        request,
        "pages/private/portal/announcement_detail.html",
        {"announcement": announcement},
    )
