"""Rotas do portal institucional e da frente pública."""

from django.urls import path

from . import views


app_name = "portal"

urlpatterns = [
    path("", views.inicio_view, name="inicio"),
    path("espaco-aberto/", views.espaco_aberto_view, name="espaco-aberto"),
    path("espaco-aberto/conteudos/", views.lista_conteudos_view, name="lista-conteudos"),
    path(
        "espaco-aberto/conteudos/novo/",
        views.criar_conteudo_view,
        name="gestao-criar-conteudo",
    ),
    path(
        "espaco-aberto/conteudos/<slug:slug>/editar/",
        views.editar_conteudo_view,
        name="gestao-editar-conteudo",
    ),
    path(
        "espaco-aberto/conteudos/<slug:slug>/remover/",
        views.remover_conteudo_view,
        name="gestao-remover-conteudo",
    ),
    path(
        "espaco-aberto/conteudos/gestao/",
        views.gestao_conteudos_view,
        name="gestao-conteudos",
    ),
    path(
        "espaco-aberto/conteudos/<slug:slug>/",
        views.detalhe_conteudo_view,
        name="detalhe-conteudo",
    ),
    path("sobre/", views.sobre_view, name="sobre"),
    path("contato/", views.contato_view, name="contato"),
    path("noticias-e-editais/", views.lista_conteudos_view, name="lista-publicacoes"),
    path(
        "noticias-e-editais/<slug:slug>/",
        views.detalhe_conteudo_view,
        name="detalhe-publicacao",
    ),
]
