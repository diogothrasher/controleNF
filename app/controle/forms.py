from django import forms
from .models import ControleInterno
from core.forms import BootstrapFormMixin


class ControleInternoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ControleInterno
        fields = [
            "nota_fiscal",
            "ticket",
            "data_chegada",
            "data_analise",
            "data_saida",
            "status_analise",
            "destino",
            "observacoes",
        ]
