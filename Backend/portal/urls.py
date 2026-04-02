"""Rotas do portal institucional e da frente pública."""

from django.urls import path

from . import views


app_name = "portal"

urlpatterns = [
    path("", views.inicio_view, name="inicio"),
    path("sobre/", views.sobre_view, name="sobre"),
    path("contato/", views.contato_view, name="contato"),
    path("noticias-e-editais/", views.lista_publicacoes_view, name="lista-publicacoes"),
    path(
        "noticias-e-editais/<slug:slug>/",
        views.detalhe_publicacao_view,
        name="detalhe-publicacao",
    ),
]
