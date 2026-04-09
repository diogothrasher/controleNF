from django.db import models
from django.core.exceptions import ValidationError


class ControleInterno(models.Model):
    STATUS_AGUARDANDO = "aguardando"
    STATUS_ANALISE = "em_analise"
    STATUS_FINALIZADO = "finalizado"

    STATUS_CHOICES = [
        (STATUS_AGUARDANDO, "Aguardando análise"),
        (STATUS_ANALISE, "Em análise"),
        (STATUS_FINALIZADO, "Finalizado"),
    ]

    tipo_documento = models.CharField(max_length=20, choices=[("NF", "Nota Fiscal"), ("TICKET", "Ticket")])
    documento_id = models.IntegerField()
    nota_fiscal = models.ForeignKey("documentos.NotaFiscal", null=True, blank=True, on_delete=models.CASCADE, related_name="controles")
    ticket = models.ForeignKey("documentos.Ticket", null=True, blank=True, on_delete=models.CASCADE, related_name="controles")
    data_chegada = models.DateField()
    data_analise = models.DateField(null=True, blank=True)
    data_saida = models.DateField(null=True, blank=True)
    status_analise = models.CharField(max_length=20, choices=STATUS_CHOICES)
    destino = models.CharField(max_length=255, blank=True)
    observacoes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Controle Interno"
        verbose_name_plural = "Controle Interno"

    def clean(self):
        if self.tipo_documento == "NF" and not self.nota_fiscal:
            raise ValidationError("Informe a Nota Fiscal correspondente.")
        if self.tipo_documento == "TICKET" and not self.ticket:
            raise ValidationError("Informe o Ticket correspondente.")

    def save(self, *args, **kwargs):
        if self.nota_fiscal:
            self.tipo_documento = "NF"
            self.documento_id = self.nota_fiscal_id
        elif self.ticket:
            self.tipo_documento = "TICKET"
            self.documento_id = self.ticket_id
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.get_tipo_documento_display()} {self.documento_id}"
