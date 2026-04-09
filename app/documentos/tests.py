from django.test import TestCase
from cadastros.models import Secretaria, Fornecedor
from .models import NotaFiscal


class NotaFiscalModelTest(TestCase):
    def setUp(self):
        self.secretaria = Secretaria.objects.create(nome="Sec", sigla="SEC")
        self.fornecedor = Fornecedor.objects.create(razao_social="Fornecedor", cnpj_cpf="00.000.000/0001-00")

    def test_unique_nf(self):
        NotaFiscal.objects.create(
            numero="123",
            serie="1",
            tipo=NotaFiscal.TIPO_SERVICO,
            data_emissao="2026-02-01",
            data_recebimento="2026-02-02",
            fornecedor=self.fornecedor,
            secretaria_atual=self.secretaria,
            valor=100,
            status=NotaFiscal.STATUS_RECEBIDA,
        )
        with self.assertRaises(Exception):
            NotaFiscal.objects.create(
                numero="123",
                serie="1",
                tipo=NotaFiscal.TIPO_SERVICO,
                data_emissao="2026-02-01",
                data_recebimento="2026-02-02",
                fornecedor=self.fornecedor,
                secretaria_atual=self.secretaria,
                valor=100,
                status=NotaFiscal.STATUS_RECEBIDA,
            )
