"""Rotas de navegação dos laboratórios."""

from django.urls import path

from . import views


app_name = "labs"

urlpatterns = [
    path("", views.lista_laboratorios_view, name="lista"),
    path("gestao/", views.gestao_laboratorios_view, name="gestao-lista"),
    path("gestao/novo/", views.criar_laboratorio_view, name="gestao-criar"),
    path("gestao/<slug:slug>/editar/", views.editar_laboratorio_view, name="gestao-editar"),
    path("gestao/<slug:slug>/remover/", views.remover_laboratorio_view, name="gestao-remover"),
    path("<slug:slug>/", views.detalhe_laboratorio_view, name="detalhe"),
]
