"""Views do módulo de contas com foco em autenticação e aprovações."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import FormularioCadastro, FormularioEntrar, FormularioPerfil
from .models import ApprovalRequest


def cadastro_view(request):
    """Exibe e processa o formulário de criação de conta."""

    if request.user.is_authenticated:
        return redirect("core:painel")

    form = FormularioCadastro(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(
            request,
            "Solicitação recebida. Assim que a conta for validada, o acesso às áreas internas ficará disponível.",
        )
        return redirect("accounts:entrar")

    return render(request, "pages/public/register.html", {"form": form})


def entrar_view(request):
    """Autentica o usuário e o encaminha para a área interna."""

    if request.user.is_authenticated:
        return redirect("core:painel")

    form = FormularioEntrar(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        if not request.user.is_approved:
            messages.warning(
                request,
                "Seu perfil foi autenticado, mas ainda está aguardando validação para uso completo da plataforma.",
            )
        return redirect("core:painel")

    return render(request, "pages/public/login.html", {"form": form})


@login_required
def sair_view(request):
    """Encerra a sessão atual e devolve a pessoa à frente pública."""

    logout(request)
    messages.info(request, "Sua sessão foi encerrada.")
    return redirect("portal:inicio")


@login_required
def perfil_view(request):
    """Mostra o perfil e permite ajustar dados pessoais não sensíveis."""

    form = FormularioPerfil(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Perfil atualizado com sucesso.")
        return redirect("accounts:perfil")

    context = {
        "form": form,
        "role_assignments": request.user.role_assignments.select_related("lab"),
        "approval_request": getattr(request.user, "approval_request", None),
    }
    return render(request, "pages/private/accounts/profile.html", context)


@login_required
def fila_aprovacoes_view(request):
    """Lista apenas as solicitações dentro do escopo de revisão do usuário."""

    if not request.user.can_review_approvals():
        messages.error(request, "Você não possui permissão para revisar aprovações.")
        return redirect("core:painel")

    approvals = request.user.approval_requests_to_review().select_related(
        "user",
        "requested_lab",
    )
    return render(
        request,
        "pages/private/accounts/approval_queue.html",
        {"approval_requests": approvals},
    )


@login_required
@require_POST
def processar_aprovacao_view(request, pk):
    """Aprova ou rejeita uma solicitação preservando o controle por laboratório."""

    approval_request = get_object_or_404(
        ApprovalRequest.objects.select_related("requested_lab", "user"),
        pk=pk,
    )
    if not request.user.can_review_approvals(lab=approval_request.requested_lab):
        messages.error(request, "A solicitação informada não está no seu escopo de revisão.")
        return redirect("accounts:fila-aprovacoes")

    action = request.POST.get("action")
    notes = request.POST.get("notes", "").strip()
    if action == "approve":
        approval_request.approve(request.user, notes=notes)
        messages.success(request, "Solicitação aprovada e acesso liberado.")
    elif action == "reject":
        approval_request.reject(request.user, notes=notes)
        messages.warning(request, "Solicitação rejeitada.")
    else:
        messages.error(request, "Ação de revisão inválida.")

    return redirect("accounts:fila-aprovacoes")
