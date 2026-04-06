"""Views do portal institucional, do Espaco Aberto e da gestao publica."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render

from academic.models import Formation
from accounts.models import PlatformRole
from labs.models import Lab
from projects.models import Project

from .forms import FormularioContato, FormularioConteudoEspacoAberto
from .models import Announcement


def _laboratorios_no_escopo(user):
    """Retorna os laboratorios que a pessoa pode administrar."""

    queryset = Lab.objects.all()
    if user.has_role(PlatformRole.ADMIN):
        return queryset

    teacher_assignments = user.role_assignments.filter(role=PlatformRole.TEACHER)
    if teacher_assignments.filter(lab__isnull=True).exists():
        return queryset

    return queryset.filter(
        pk__in=teacher_assignments.filter(lab__isnull=False).values_list("lab_id", flat=True)
    ).distinct()


def _conteudos_no_escopo(user):
    """Filtra os conteudos editaveis conforme o papel autenticado."""

    queryset = Announcement.objects.select_related("lab")
    if user.has_role(PlatformRole.ADMIN):
        return queryset

    teacher_assignments = user.role_assignments.filter(role=PlatformRole.TEACHER)
    if teacher_assignments.filter(lab__isnull=True).exists():
        return queryset

    return queryset.filter(
        lab_id__in=teacher_assignments.filter(lab__isnull=False).values_list("lab_id", flat=True)
    )


def _contexto_espaco_aberto():
    """Centraliza os dados publicos usados na home e no Espaco Aberto."""

    featured_labs = list(
        Lab.objects.filter(is_active=True, is_featured=True).order_by("name")[:4]
    )
    if not featured_labs:
        featured_labs = list(Lab.objects.filter(is_active=True).order_by("name")[:4])

    featured_contents = list(
        Announcement.objects.filter(is_published=True, is_featured=True)
        .select_related("lab")
        .order_by("-published_at")[:4]
    )
    if not featured_contents:
        featured_contents = list(
            Announcement.objects.filter(is_published=True)
            .select_related("lab")
            .order_by("-published_at")[:4]
        )

    return {
        "featured_labs": featured_labs,
        "featured_contents": featured_contents,
        "recent_contents": Announcement.objects.filter(is_published=True)
        .select_related("lab")
        .order_by("-published_at")[:6],
        "labs_count": Lab.objects.filter(is_active=True).count(),
        "contents_count": Announcement.objects.filter(is_published=True).count(),
        "formations_count": Formation.objects.filter(is_published=True).count(),
        "projects_count": Project.objects.filter(is_public=True).count(),
    }


def _configurar_formulario_conteudo(form, user):
    """Restringe a selecao de laboratorio ao escopo do perfil autenticado."""

    if user.has_role(PlatformRole.ADMIN):
        form.fields["lab"].queryset = Lab.objects.all().order_by("name")
        return form

    form.fields["lab"].queryset = _laboratorios_no_escopo(user).order_by("name")
    form.fields["lab"].required = True
    form.fields["lab"].empty_label = None
    return form


def _validar_escopo_do_conteudo(request, announcement):
    """Confirma se o conteudo esta sendo salvo dentro do escopo permitido."""

    if announcement.lab is None and not request.user.has_role(PlatformRole.ADMIN):
        messages.error(
            request,
            "Conteudos sem laboratorio vinculado so podem ser publicados por administradores.",
        )
        return False

    if announcement.lab and not request.user.can_manage_open_space(lab=announcement.lab):
        messages.error(
            request,
            "O laboratorio selecionado nao esta dentro do seu escopo de gestao.",
        )
        return False

    return True


def _redirecionar_sem_permissao(request):
    """Padroniza a resposta para acessos sem permissao de gestao publica."""

    messages.error(request, "Seu perfil nao possui acesso a gestao do Espaco Aberto.")
    return redirect("core:painel")


def inicio_view(request):
    """Entrega a home publica com foco em divulgacao do Espaco Aberto."""

    return render(request, "pages/public/home.html", _contexto_espaco_aberto())


def espaco_aberto_view(request):
    """Consolida a entrada publica para labs e conteudos produzidos."""

    return render(request, "pages/public/open_space/index.html", _contexto_espaco_aberto())


def sobre_view(request):
    """Apresenta a proposta institucional do ecossistema em pagina propria."""

    return render(request, "pages/public/about.html")


def contato_view(request):
    """Recebe mensagens institucionais sem depender de servicos externos."""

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
            "Mensagem registrada com sucesso. Em ambiente local ela tambem aparece no console do servidor.",
        )
        return redirect("portal:contato")

    return render(request, "pages/public/contact.html", {"form": form})


def lista_conteudos_view(request):
    """Lista os conteudos publicados no Espaco Aberto."""

    announcements = Announcement.objects.filter(is_published=True).select_related("lab")
    return render(
        request,
        "pages/public/open_space/content_list.html",
        {"announcements": announcements},
    )


def detalhe_conteudo_view(request, slug):
    """Exibe um conteudo publico especifico do Espaco Aberto."""

    announcement = get_object_or_404(
        Announcement.objects.select_related("lab"),
        slug=slug,
        is_published=True,
    )
    return render(
        request,
        "pages/public/open_space/content_detail.html",
        {"announcement": announcement},
    )


@login_required
def gestao_conteudos_view(request):
    """Lista os conteudos publicos dentro do escopo de gestao do usuario."""

    if not request.user.can_manage_open_space():
        return _redirecionar_sem_permissao(request)

    announcements = _conteudos_no_escopo(request.user).order_by("-published_at", "-created_at")
    return render(
        request,
        "pages/private/portal/management_list.html",
        {"announcements": announcements},
    )


@login_required
def criar_conteudo_view(request):
    """Cria um novo conteudo para a camada publica do Espaco Aberto."""

    if not request.user.can_manage_open_space():
        return _redirecionar_sem_permissao(request)

    form = _configurar_formulario_conteudo(
        FormularioConteudoEspacoAberto(request.POST or None),
        request.user,
    )
    if request.method == "POST" and form.is_valid():
        announcement = form.save(commit=False)
        if _validar_escopo_do_conteudo(request, announcement):
            announcement.save()
            messages.success(
                request,
                f"Conteudo publico '{announcement.title}' criado com sucesso.",
            )
            return redirect("portal:gestao-conteudos")

    return render(
        request,
        "pages/private/management/form.html",
        {
            "form": form,
            "page_kicker": "Gestao de conteudos",
            "page_title": "Novo conteudo do Espaco Aberto",
            "page_copy": "Publique materiais, noticias e editais na camada aberta da plataforma.",
            "submit_label": "Publicar conteudo",
            "back_url": "portal:gestao-conteudos",
        },
    )


@login_required
def editar_conteudo_view(request, slug):
    """Atualiza um conteudo publico dentro do escopo permitido."""

    if not request.user.can_manage_open_space():
        return _redirecionar_sem_permissao(request)

    announcement = get_object_or_404(_conteudos_no_escopo(request.user), slug=slug)
    form = _configurar_formulario_conteudo(
        FormularioConteudoEspacoAberto(request.POST or None, instance=announcement),
        request.user,
    )
    if request.method == "POST" and form.is_valid():
        announcement = form.save(commit=False)
        if _validar_escopo_do_conteudo(request, announcement):
            announcement.save()
            messages.success(
                request,
                f"Conteudo publico '{announcement.title}' atualizado com sucesso.",
            )
            return redirect("portal:gestao-conteudos")

    return render(
        request,
        "pages/private/management/form.html",
        {
            "form": form,
            "page_kicker": "Gestao de conteudos",
            "page_title": f"Editar {announcement.title}",
            "page_copy": "Mantenha a home e o Espaco Aberto alinhados com a divulgacao atual.",
            "submit_label": "Salvar alteracoes",
            "back_url": "portal:gestao-conteudos",
        },
    )


@login_required
def remover_conteudo_view(request, slug):
    """Remove um conteudo publico visivel no Espaco Aberto."""

    if not request.user.can_manage_open_space():
        return _redirecionar_sem_permissao(request)

    announcement = get_object_or_404(_conteudos_no_escopo(request.user), slug=slug)
    if request.method == "POST":
        titulo = announcement.title
        announcement.delete()
        messages.success(request, f"Conteudo publico '{titulo}' removido com sucesso.")
        return redirect("portal:gestao-conteudos")

    return render(
        request,
        "pages/private/management/confirm_delete.html",
        {
            "page_kicker": "Gestao de conteudos",
            "page_title": f"Remover {announcement.title}",
            "page_copy": "Essa acao tira o conteudo do Espaco Aberto e do historico publico.",
            "confirm_label": "Remover conteudo",
            "cancel_url": "portal:gestao-conteudos",
        },
    )
