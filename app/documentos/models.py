from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings
from django.utils import timezone


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class NotaFiscal(BaseModel):
    TIPO_SERVICO = "nf_servico"
    TIPO_PRODUTO = "nf_produto"
    TIPO_ELETRONICA = "nf_eletronica"
    TIPO_FATURA = "fatura"
    TIPO_RECIBO = "recibo"

    STATUS_RECEBIDA = "recebida"
    STATUS_ENCAMINHADA = "encaminhada"
    STATUS_EM_ANALISE = "em_analise"
    STATUS_LIQUIDADA = "liquidada"
    STATUS_AGUARDANDO = "aguardando_pagamento"
    STATUS_PAGA = "paga"
    STATUS_DEVOLVIDA = "devolvida"
    STATUS_CANCELADA = "cancelada"

    TIPO_CHOICES = [
        (TIPO_SERVICO, "NF Serviço"),
        (TIPO_PRODUTO, "NF Produto"),
        (TIPO_ELETRONICA, "NF Eletrônica"),
        (TIPO_FATURA, "Fatura"),
        (TIPO_RECIBO, "Recibo"),
    ]

    STATUS_CHOICES = [
        (STATUS_RECEBIDA, "Recebida"),
        (STATUS_ENCAMINHADA, "Encaminhada"),
        (STATUS_EM_ANALISE, "Em análise"),
        (STATUS_LIQUIDADA, "Liquidada"),
        (STATUS_AGUARDANDO, "Aguardando pagamento"),
        (STATUS_PAGA, "Paga"),
        (STATUS_DEVOLVIDA, "Devolvida"),
        (STATUS_CANCELADA, "Cancelada"),
    ]
    STATUS_CHOICES_ACTIVE = [
        (STATUS_RECEBIDA, "Recebida"),
        (STATUS_EM_ANALISE, "Em análise"),
        (STATUS_ENCAMINHADA, "Encaminhada"),
        (STATUS_DEVOLVIDA, "Devolvida"),
    ]

    numero = models.CharField(max_length=50)
    serie = models.CharField(max_length=50)
    tipo = models.CharField(max_length=30, choices=TIPO_CHOICES)
    data_emissao = models.DateField()
    data_recebimento = models.DateField()
    numero_processo_betha = models.CharField(max_length=100, default="")
    numero_solicitacao_fornecimento_sf = models.CharField(max_length=100, default="")
    fornecedor = models.ForeignKey("cadastros.Fornecedor", on_delete=models.PROTECT, related_name="notas")
    secretaria_atual = models.ForeignKey("cadastros.Secretaria", on_delete=models.PROTECT, related_name="notas_atuais")
    secretaria_origem = models.ForeignKey(
        "cadastros.Secretaria",
        on_delete=models.PROTECT,
        related_name="notas_origem",
        null=True,
        blank=True,
    )
    despesa = models.ForeignKey(
        "cadastros.Despesa",
        on_delete=models.PROTECT,
        related_name="notas",
        null=True,
        blank=True,
    )
    empenho = models.ForeignKey(
        "cadastros.Empenho",
        on_delete=models.PROTECT,
        related_name="notas",
        null=True,
        blank=True,
    )
    valor_empenho = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    valor = models.DecimalField(max_digits=15, decimal_places=2)
    valor_empenhado = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES)
    data_liquidacao = models.DateField(null=True, blank=True)
    data_pagamento = models.DateField(null=True, blank=True)
    observacoes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Nota Fiscal"
        verbose_name_plural = "Notas Fiscais"
        constraints = [
            models.UniqueConstraint(
                fields=["fornecedor", "numero", "serie", "tipo", "data_emissao"],
                name="uniq_nf_fornecedor_numero_serie_tipo_data",
            )
        ]

    @property
    def data_status(self):
        if self.status in {self.STATUS_RECEBIDA, self.STATUS_ENCAMINHADA, self.STATUS_EM_ANALISE}:
            return self.data_recebimento
        if self.status == self.STATUS_LIQUIDADA:
            return self.data_liquidacao
        if self.status == self.STATUS_PAGA:
            return self.data_pagamento
        return None

    def __str__(self) -> str:
        return f"NF {self.numero}/{self.serie}"


class NotaFiscalStatusHistorico(models.Model):
    ORIGEM_MANUAL = "manual"
    ORIGEM_AUTOMATICA = "automatica"

    ORIGEM_CHOICES = [
        (ORIGEM_MANUAL, "Manual"),
        (ORIGEM_AUTOMATICA, "Automática"),
    ]

    nota_fiscal = models.ForeignKey(
        NotaFiscal,
        on_delete=models.CASCADE,
        related_name="historico_status",
    )
    status_anterior = models.CharField(max_length=30, blank=True, default="")
    status_novo = models.CharField(max_length=30, choices=NotaFiscal.STATUS_CHOICES)
    data_mudanca = models.DateTimeField(default=timezone.now, db_index=True)
    alterado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="alteracoes_status_nota",
    )
    origem = models.CharField(max_length=20, choices=ORIGEM_CHOICES, default=ORIGEM_MANUAL)

    class Meta:
        verbose_name = "Histórico de Status da Nota"
        verbose_name_plural = "Históricos de Status das Notas"
        ordering = ["-data_mudanca", "-id"]

    def __str__(self) -> str:
        return f"NF {self.nota_fiscal_id}: {self.status_anterior} -> {self.status_novo}"


class Ticket(BaseModel):
    numero_ticket = models.IntegerField(null=True, blank=True)
    placa_veiculo = models.CharField(max_length=20)
    data = models.DateField()
    horario = models.TimeField()
    peso_kg = models.DecimalField(max_digits=15, decimal_places=2)
    secretaria = models.ForeignKey("cadastros.Secretaria", on_delete=models.PROTECT, related_name="tickets")

    class Meta:
        verbose_name = "Ticket"
        verbose_name_plural = "Tickets"
        constraints = [
            models.UniqueConstraint(
                fields=["placa_veiculo", "data", "horario"],
                name="uniq_ticket_placa_data_hora",
            )
        ]

    def __str__(self) -> str:
        return f"{self.placa_veiculo} - {self.data}"


class Movimentacao(BaseModel):
    TIPO_RECEBIMENTO = "recebimento"
    TIPO_ENCAMINHAMENTO = "encaminhamento"
    TIPO_DEVOLUCAO = "devolucao"
    TIPO_LIQUIDACAO = "liquidacao"
    TIPO_PAGAMENTO = "pagamento"

    TIPO_CHOICES = [
        (TIPO_RECEBIMENTO, "Recebimento"),
        (TIPO_ENCAMINHAMENTO, "Encaminhamento"),
        (TIPO_DEVOLUCAO, "Devolução"),
        (TIPO_LIQUIDACAO, "Liquidação"),
        (TIPO_PAGAMENTO, "Pagamento"),
    ]

    tipo_documento = models.CharField(max_length=20, choices=[("NF", "Nota Fiscal"), ("TICKET", "Ticket")])
    documento_id = models.IntegerField()
    nota_fiscal = models.ForeignKey(NotaFiscal, null=True, blank=True, on_delete=models.CASCADE, related_name="movimentacoes")
    ticket = models.ForeignKey(Ticket, null=True, blank=True, on_delete=models.CASCADE, related_name="movimentacoes")
    secretaria_origem = models.ForeignKey("cadastros.Secretaria", on_delete=models.PROTECT, related_name="movimentacoes_origem")
    secretaria_destino = models.ForeignKey("cadastros.Secretaria", on_delete=models.PROTECT, related_name="movimentacoes_destino")
    servidor = models.ForeignKey("cadastros.Servidor", on_delete=models.PROTECT, related_name="movimentacoes")
    data_movimentacao = models.DateTimeField()
    tipo_movimentacao = models.CharField(max_length=20, choices=TIPO_CHOICES)
    status_anterior = models.CharField(max_length=50)
    status_novo = models.CharField(max_length=50)
    observacao = models.TextField(blank=True)

    class Meta:
        verbose_name = "Movimentação"
        verbose_name_plural = "Movimentações"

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
        return f"{self.tipo_documento} {self.documento_id}"
