"""Rotas públicas e internas do módulo de contas."""

from django.urls import path

from . import views


app_name = "accounts"

urlpatterns = [
    path("cadastro/", views.cadastro_view, name="cadastro"),
    path("entrar/", views.entrar_view, name="entrar"),
    path("sair/", views.sair_view, name="sair"),
    path("perfil/", views.perfil_view, name="perfil"),
    path("aprovacoes/", views.fila_aprovacoes_view, name="fila-aprovacoes"),
    path(
        "aprovacoes/<int:pk>/processar/",
        views.processar_aprovacao_view,
        name="processar-aprovacao",
    ),
]
