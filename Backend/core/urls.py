"""Rotas do painel interno principal."""

from django.urls import path

from . import views


app_name = "core"

urlpatterns = [
    path("", views.painel_view, name="painel"),
    path("secoes/<slug:secao>/", views.painel_secao_view, name="painel-secao"),
]
