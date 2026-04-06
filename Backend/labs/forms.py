"""Formulários de gestão do catálogo público de laboratórios."""

from django import forms
from django.utils.text import slugify

from .models import Lab


class FormularioLaboratorio(forms.ModelForm):
    """Centraliza a criação e edição dos laboratórios exibidos no Espaço Aberto."""

    slug = forms.SlugField(
        label="Slug",
        required=False,
        help_text="Se ficar em branco, será gerado automaticamente a partir do nome.",
    )

    class Meta:
        model = Lab
        fields = (
            "name",
            "slug",
            "region",
            "summary",
            "description",
            "location",
            "contact_email",
            "is_active",
            "is_featured",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
        }

    def clean_slug(self):
        """Gera um slug estável quando o formulário é salvo sem preenchimento manual."""

        slug = (self.cleaned_data.get("slug") or "").strip()
        if slug:
            return slug

        generated = slugify(self.cleaned_data.get("name", ""))
        if not generated:
            raise forms.ValidationError("Informe um nome válido para gerar o slug.")
        return generated
