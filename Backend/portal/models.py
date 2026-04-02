"""Modelos de publicações institucionais do portal."""

from django.db import models
from django.urls import reverse


class AnnouncementCategory(models.TextChoices):
    """Categorias editoriais aceitas nas publicações do portal."""

    NOTICE = "aviso", "Aviso"
    PUBLIC_CALL = "edital", "Edital"
    NEWS = "noticia", "Notícia"


class Announcement(models.Model):
    """Publicação institucional vinculada opcionalmente a um laboratório."""

    lab = models.ForeignKey(
        "labs.Lab",
        verbose_name="laboratório",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="announcements",
    )
    title = models.CharField("título", max_length=180)
    slug = models.SlugField("slug", max_length=200, unique=True)
    summary = models.CharField("resumo", max_length=255)
    body = models.TextField("conteúdo")
    category = models.CharField(
        "categoria",
        max_length=20,
        choices=AnnouncementCategory.choices,
        default=AnnouncementCategory.NEWS,
    )
    is_published = models.BooleanField("publicado", default=True)
    is_featured = models.BooleanField("destaque", default=False)
    published_at = models.DateTimeField("publicado em")
    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ("-published_at", "-created_at")
        verbose_name = "anúncio"
        verbose_name_plural = "anúncios"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """Expõe a rota canônica do detalhe da publicação."""

        return reverse("portal:detalhe-publicacao", kwargs={"slug": self.slug})
