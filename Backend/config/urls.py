"""Arquivo central de rotas do projeto Django."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path


admin.site.site_header = "Administração do LabMaker"
admin.site.site_title = "Gestão do LabMaker"
admin.site.index_title = "Gestão da Plataforma"


urlpatterns = [
    path("painel/admin/", admin.site.urls),
    path("", include("portal.urls")),
    path("contas/", include("accounts.urls")),
    path("labs/", include("labs.urls")),
    path("academico/", include("academic.urls")),
    path("projetos/", include("projects.urls")),
    path("painel/documentacao/", include("ops_docs.urls")),
    path("painel/", include("core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
