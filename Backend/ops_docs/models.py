"""Modelos de apoio ao rastreamento de gerações de documentação."""

from django.db import models


class DocumentationSnapshot(models.Model):
    """Registra quando a documentação formal foi gerada e onde ficou salva."""

    generated_at = models.DateTimeField("gerado em", auto_now_add=True)
    output_path = models.CharField("caminho de saída", max_length=255)
    notes = models.TextField("observações", blank=True)

    class Meta:
        ordering = ("-generated_at",)
        verbose_name = "snapshot de documentação"
        verbose_name_plural = "snapshots de documentação"

    def __str__(self):
        return f"Documentação em {self.generated_at:%d/%m/%Y %H:%M}"
