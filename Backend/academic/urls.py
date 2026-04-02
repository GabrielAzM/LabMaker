"""Rotas do núcleo acadêmico."""

from django.urls import path

from . import views


app_name = "academic"

urlpatterns = [
    path("", views.inicio_academico_view, name="inicio"),
    path("formacoes/<slug:slug>/", views.detalhe_formacao_view, name="detalhe-formacao"),
    path("turmas/<int:pk>/", views.detalhe_turma_view, name="detalhe-turma"),
    path("turmas/<int:pk>/inscrever/", views.inscrever_view, name="inscrever"),
    path("turmas/<int:pk>/presenca/", views.gerenciar_presenca_view, name="presenca"),
    path("minhas-inscricoes/", views.minhas_inscricoes_view, name="minhas-inscricoes"),
    path(
        "inscricoes/<int:enrollment_pk>/certificado/",
        views.baixar_certificado_view,
        name="baixar-certificado",
    ),
]
