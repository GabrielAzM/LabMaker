"""Formularios do portal institucional e do Espaco Aberto."""

from django import forms
from django.utils import timezone
from django.utils.text import slugify

from .models import Announcement


class FormularioContato(forms.Form):
    """Coleta mensagens enviadas pelo formulario interno de contato."""

    name = forms.CharField(label="Nome", max_length=120)
    email = forms.EmailField(label="E-mail")
    subject = forms.CharField(label="Assunto", max_length=160)
    message = forms.CharField(
        label="Mensagem",
        widget=forms.Textarea(attrs={"rows": 5}),
    )


class FormularioConteudoEspacoAberto(forms.ModelForm):
    """Cria e atualiza conteudos publicos exibidos no Espaco Aberto."""

    slug = forms.SlugField(
        label="Slug",
        required=False,
        help_text="Se ficar em branco, sera gerado automaticamente a partir do titulo.",
    )
    published_at = forms.DateTimeField(
        label="Publicado em",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
    )

    class Meta:
        model = Announcement
        fields = (
            "title",
            "slug",
            "lab",
            "category",
            "summary",
            "body",
            "is_published",
            "is_featured",
            "published_at",
        )
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 3}),
            "body": forms.Textarea(attrs={"rows": 8}),
        }

    def __init__(self, *args, **kwargs):
        """Preenche o campo de data em formato compativel com o controle nativo."""

        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.published_at:
            self.initial["published_at"] = timezone.localtime(
                self.instance.published_at
            ).strftime("%Y-%m-%dT%H:%M")
        elif not self.is_bound:
            self.initial["published_at"] = timezone.localtime(timezone.now()).strftime(
                "%Y-%m-%dT%H:%M"
            )

    def clean_slug(self):
        """Gera slug a partir do titulo quando o formulario e salvo sem preenchimento."""

        slug = (self.cleaned_data.get("slug") or "").strip()
        if slug:
            return slug

        generated = slugify(self.cleaned_data.get("title", ""))
        if not generated:
            raise forms.ValidationError("Informe um titulo valido para gerar o slug.")
        return generated
