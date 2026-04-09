from django.conf import settings
from django.db import models


class HistoricoAlteracao(models.Model):
    tabela_afetada = models.CharField(max_length=100)
    campo_afetado = models.CharField(max_length=100)
    id_registro = models.IntegerField()
    valor_anterior = models.TextField(null=True, blank=True)
    valor_novo = models.TextField(null=True, blank=True)
    data_alteracao = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        verbose_name = "Histórico de Alteração"
        verbose_name_plural = "Histórico de Alterações"
        ordering = ["-data_alteracao"]

    def __str__(self) -> str:
        return f"{self.tabela_afetada} {self.campo_afetado}"
