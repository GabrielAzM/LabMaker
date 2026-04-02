"""Rotas de navegação dos laboratórios."""

from django.urls import path

from . import views


app_name = "labs"

urlpatterns = [
    path("", views.lista_laboratorios_view, name="lista"),
    path("<slug:slug>/", views.detalhe_laboratorio_view, name="detalhe"),
]
