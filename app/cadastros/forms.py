from django import forms
from .models import Secretaria, Servidor, Fornecedor, Despesa, Empenho, Versao
from core.forms import BootstrapFormMixin, SpreadsheetImportForm
from core.cnpj_utils import normalize_cnpj, is_valid_cnpj_format


class SecretariaForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Secretaria
        fields = ["nome", "sigla", "responsavel", "telefone", "email", "ativa"]


class ServidorForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Servidor
        fields = ["nome", "matricula", "cargo", "secretaria", "email", "telefone", "ativo"]


class FornecedorForm(BootstrapFormMixin, forms.ModelForm):
    def clean_cnpj_cpf(self):
        value = self.cleaned_data.get("cnpj_cpf", "")
        if not value:
            return value
        normalized = normalize_cnpj(value)
        # CPF (11 dígitos) é aceito sem validação de formato CNPJ
        if len(normalized) == 11:
            return normalized
        if not is_valid_cnpj_format(normalized):
            raise forms.ValidationError(
                "CNPJ em formato inválido. Aceito: numérico (XX.XXX.XXX/XXXX-XX) "
                "ou alfanumérico (XA.B2C.DEF/XXXX-XX)."
            )
        return normalized

    class Meta:
        model = Fornecedor
        fields = [
            "razao_social",
            "nome_fantasia",
            "cnpj_cpf",
            "inscricao_estadual",
            "endereco",
            "cidade",
            "uf",
            "cep",
            "telefone",
            "email",
            "banco",
            "agencia",
            "conta",
            "ativo",
        ]


class DespesaForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Despesa
        fields = ["numero_despesa", "secretaria", "valor_despesa"]


class EmpenhoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Empenho
        fields = [
            "numero_empenho",
            "numero_despesa",
            "valor_empenho",
            "dotacao",
            "elemento_despesa",
            "fonte_recurso",
            "secretaria",
            "fornecedor",
            "status",
        ]


class VersaoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Versao
        fields = ["numero_versao", "data_lancamento", "descricao", "ativa"]


class EmpenhoImportForm(SpreadsheetImportForm):
    pass
