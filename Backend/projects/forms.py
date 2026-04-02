"""Formulários do módulo de projetos."""

from django import forms


class FormularioCandidaturaProjeto(forms.Form):
    """Coleta a motivação da pessoa interessada em participar do projeto."""

    motivation = forms.CharField(
        label="Por que você quer participar deste projeto?",
        widget=forms.Textarea(attrs={"rows": 4}),
    )


class FormularioMensagemProjeto(forms.Form):
    """Recebe atualizações internas publicadas no mural do projeto."""

    body = forms.CharField(
        label="Atualização interna",
        widget=forms.Textarea(attrs={"rows": 3}),
    )
