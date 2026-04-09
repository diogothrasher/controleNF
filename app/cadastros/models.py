from django.db import models


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Secretaria(BaseModel):
    nome = models.CharField(max_length=255)
    sigla = models.CharField(max_length=50)
    responsavel = models.CharField(max_length=255, blank=True)
    telefone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    ativa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Secretaria"
        verbose_name_plural = "Secretarias"

    def __str__(self) -> str:
        return f"{self.sigla} - {self.nome}"


class Servidor(BaseModel):
    nome = models.CharField(max_length=255)
    matricula = models.CharField(max_length=50, blank=True)
    cargo = models.CharField(max_length=255)
    secretaria = models.ForeignKey(Secretaria, on_delete=models.PROTECT, related_name="servidores")
    email = models.EmailField(blank=True)
    telefone = models.CharField(max_length=50, blank=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Servidor"
        verbose_name_plural = "Servidores"

    def __str__(self) -> str:
        return self.nome


class Fornecedor(BaseModel):
    razao_social = models.CharField(max_length=255)
    nome_fantasia = models.CharField(max_length=255, blank=True)
    cnpj_cpf = models.CharField(max_length=20)
    inscricao_estadual = models.CharField(max_length=50, blank=True)
    endereco = models.CharField(max_length=255, blank=True)
    cidade = models.CharField(max_length=255, blank=True)
    uf = models.CharField(max_length=2, blank=True)
    cep = models.CharField(max_length=20, blank=True)
    telefone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    banco = models.CharField(max_length=50, blank=True)
    agencia = models.CharField(max_length=20, blank=True)
    conta = models.CharField(max_length=30, blank=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Fornecedor"
        verbose_name_plural = "Fornecedores"

    def __str__(self) -> str:
        return self.razao_social


class Despesa(BaseModel):
    numero_despesa = models.IntegerField()
    secretaria = models.ForeignKey(Secretaria, on_delete=models.PROTECT, related_name="despesas")
    valor_despesa = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)

    class Meta:
        verbose_name = "Despesa"
        verbose_name_plural = "Despesas"

    def __str__(self) -> str:
        return f"Despesa {self.numero_despesa}"


class Empenho(BaseModel):
    STATUS_ATIVO = "ativo"
    STATUS_ANULADO = "anulado"
    STATUS_ENCERRADO = "encerrado"

    STATUS_CHOICES = [
        (STATUS_ATIVO, "Ativo"),
        (STATUS_ANULADO, "Anulado"),
        (STATUS_ENCERRADO, "Encerrado"),
    ]

    numero_empenho = models.IntegerField()
    numero_despesa = models.IntegerField(null=True, blank=True)
    valor_empenho = models.DecimalField(max_digits=15, decimal_places=2)
    dotacao = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    elemento_despesa = models.IntegerField()
    fonte_recurso = models.IntegerField()
    secretaria = models.ForeignKey(Secretaria, on_delete=models.PROTECT, related_name="empenhos")
    fornecedor = models.ForeignKey(Fornecedor, on_delete=models.PROTECT, related_name="empenhos")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)

    class Meta:
        verbose_name = "Empenho"
        verbose_name_plural = "Empenhos"
        constraints = [
            models.UniqueConstraint(fields=["numero_empenho", "secretaria"], name="uniq_empenho_secretaria"),
        ]

    def __str__(self) -> str:
        return f"Empenho {self.numero_empenho}"


class Versao(BaseModel):
    numero_versao = models.CharField(max_length=20)
    data_lancamento = models.DateField()
    descricao = models.CharField(max_length=255, blank=True)
    ativa = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Versão"
        verbose_name_plural = "Versões"

    def __str__(self) -> str:
        return self.numero_versao
