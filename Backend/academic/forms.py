"""Formulários auxiliares do módulo acadêmico."""

from django import forms


class FormularioSelecaoSessao(forms.Form):
    """Mantém a sessão selecionada quando a tela de presença é reenviada."""

    session_id = forms.IntegerField(widget=forms.HiddenInput)
