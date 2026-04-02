"""Rotas do centro de documentação."""

from django.urls import path

from . import views


app_name = "ops_docs"

urlpatterns = [
    path("", views.central_documentacao_view, name="indice"),
]
