from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from cadastros.models import Secretaria, Fornecedor
from documentos.models import NotaFiscal


class RelatorioNotasTest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="u1", password="pass", role="ADMIN")
        self.secretaria = Secretaria.objects.create(nome="Sec", sigla="SEC")
        self.fornecedor = Fornecedor.objects.create(razao_social="Fornecedor", cnpj_cpf="00.000.000/0001-00")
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

    def test_relatorio_view(self):
        self.client.login(username="u1", password="pass")
        response = self.client.get(reverse("relatorio_notas"))
        self.assertEqual(response.status_code, 200)
