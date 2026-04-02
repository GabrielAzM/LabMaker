"""Modelos do catálogo de laboratórios maker do ecossistema."""

from django.db import models
from django.urls import reverse


class Lab(models.Model):
    """Representa uma unidade maker participante do ecossistema centralizado."""

    name = models.CharField("nome", max_length=150, unique=True)
    slug = models.SlugField("slug", max_length=160, unique=True)
    region = models.CharField("região", max_length=120)
    summary = models.CharField("resumo", max_length=255)
    description = models.TextField("descrição")
    location = models.CharField("localização", max_length=255)
    contact_email = models.EmailField("e-mail de contato", blank=True)
    is_active = models.BooleanField("ativo", default=True)
    is_featured = models.BooleanField("destaque", default=False)
    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "laboratório"
        verbose_name_plural = "laboratórios"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Expõe a rota canônica de detalhe do laboratório."""

        return reverse("labs:detalhe", kwargs={"slug": self.slug})
