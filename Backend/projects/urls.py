"""Rotas do módulo de projetos."""

from django.urls import path

from . import views


app_name = "projects"

urlpatterns = [
    path("", views.lista_projetos_view, name="lista"),
    path("<slug:slug>/", views.detalhe_projeto_view, name="detalhe"),
    path("<slug:slug>/candidatar/", views.candidatar_view, name="candidatar"),
    path("candidaturas/<int:pk>/avaliar/", views.avaliar_candidatura_view, name="avaliar-candidatura"),
    path("<slug:slug>/mensagens/", views.publicar_mensagem_view, name="mensagem"),
]
