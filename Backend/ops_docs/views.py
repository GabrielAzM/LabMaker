"""Views do centro de documentação gerado localmente."""

from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import DocumentationSnapshot


@login_required
def central_documentacao_view(request):
    """Lista os DOCX gerados e o histórico recente de geração da documentação."""

    docs_dir = Path(settings.DOCS_OUTPUT_DIR)
    generated_files = []
    if docs_dir.exists():
        generated_files = sorted(
            docs_dir.rglob("*.docx"),
            key=lambda path: str(path).lower(),
        )

    return render(
        request,
        "pages/private/ops_docs/index.html",
        {
            "generated_files": generated_files,
            "docs_dir": docs_dir,
            "snapshots": DocumentationSnapshot.objects.all()[:10],
        },
    )
