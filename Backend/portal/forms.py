"""Formulário de contato do portal institucional."""

from django import forms


class FormularioContato(forms.Form):
    """Coleta mensagens enviadas pelo formulário interno de contato."""

    name = forms.CharField(label="Nome", max_length=120)
    email = forms.EmailField(label="E-mail")
    subject = forms.CharField(label="Assunto", max_length=160)
    message = forms.CharField(
        label="Mensagem",
        widget=forms.Textarea(attrs={"rows": 5}),
    )
