"""Context processors compartilhados por todos os templates do projeto."""

from django.utils import timezone


def site_context(request):
    """Expõe dados globais de marca e pendências para a navegação principal."""

    pending_approvals = 0
    can_review_approvals = False
    if request.user.is_authenticated and hasattr(request.user, "can_review_approvals"):
        can_review_approvals = request.user.can_review_approvals()
        if can_review_approvals:
            pending_approvals = request.user.approval_requests_to_review().count()

    return {
        "platform_name": "Ecosistema-LabMaker",
        "current_year": timezone.now().year,
        "can_review_approvals": can_review_approvals,
        "pending_approvals_count": pending_approvals,
    }
