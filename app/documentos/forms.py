from django import forms
from django.utils.safestring import mark_safe
from .models import NotaFiscal, Ticket, Movimentacao
from cadastros.models import Fornecedor
from core.forms import BootstrapFormMixin, SpreadsheetImportForm


class FornecedorAutocompleteWidget(forms.Widget):
    input_type = "text"

    def render(self, name, value, attrs=None, renderer=None):
        display = ""
        if value:
            try:
                f = Fornecedor.objects.get(pk=value)
                display = f"{f.cnpj_cpf} - {f.razao_social}"
            except Fornecedor.DoesNotExist:
                pass
        widget_id = attrs.get("id", f"id_{name}") if attrs else f"id_{name}"
        html = f'''
        <div class="fornecedor-autocomplete position-relative">
          <input type="hidden" name="{name}" id="{widget_id}" value="{value or ''}">
          <input type="text"
                 class="form-control"
                 id="{widget_id}_search"
                 placeholder="Digite o CNPJ ou nome do fornecedor..."
                 value="{display}"
                 autocomplete="off">
          <div class="autocomplete-results list-group position-absolute w-100 shadow-sm"
               style="z-index:1050; max-height:250px; overflow-y:auto; display:none;"
               id="{widget_id}_results">
          </div>
        </div>
        <script>
        (function() {{
          var hiddenInput = document.getElementById('{widget_id}');
          var searchInput = document.getElementById('{widget_id}_search');
          var resultsDiv = document.getElementById('{widget_id}_results');
          var debounceTimer = null;

          searchInput.addEventListener('input', function() {{
            var q = this.value.trim();
            hiddenInput.value = '';
            clearTimeout(debounceTimer);
            if (q.length < 2) {{
              resultsDiv.style.display = 'none';
              resultsDiv.innerHTML = '';
              return;
            }}
            debounceTimer = setTimeout(function() {{
              fetch('/cadastros/fornecedores/buscar/?q=' + encodeURIComponent(q))
                .then(function(r) {{ return r.json(); }})
                .then(function(data) {{
                  resultsDiv.innerHTML = '';
                  if (data.length === 0) {{
                    resultsDiv.innerHTML = '<div class="list-group-item text-muted small">Nenhum fornecedor encontrado</div>';
                    resultsDiv.style.display = 'block';
                    return;
                  }}
                  data.forEach(function(f) {{
                    var item = document.createElement('a');
                    item.href = '#';
                    item.className = 'list-group-item list-group-item-action py-2';
                    item.innerHTML = '<strong>' + f.cnpj_cpf + '</strong> - ' + f.razao_social +
                      (f.nome_fantasia ? ' <small class="text-muted">(' + f.nome_fantasia + ')</small>' : '');
                    item.addEventListener('mousedown', function(e) {{
                      e.preventDefault();
                      hiddenInput.value = f.id;
                      searchInput.value = f.cnpj_cpf + ' - ' + f.razao_social;
                      resultsDiv.style.display = 'none';
                    }});
                    resultsDiv.appendChild(item);
                  }});
                  resultsDiv.style.display = 'block';
                }});
            }}, 300);
          }});

          searchInput.addEventListener('blur', function() {{
            setTimeout(function() {{ resultsDiv.style.display = 'none'; }}, 200);
          }});

          searchInput.addEventListener('focus', function() {{
            if (resultsDiv.children.length > 0 && !hiddenInput.value) {{
              resultsDiv.style.display = 'block';
            }}
          }});
        }})();
        </script>
        '''
        return mark_safe(html)

    def value_from_datadict(self, data, files, name):
        return data.get(name)


class NotaFiscalForm(BootstrapFormMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = NotaFiscal.STATUS_CHOICES_ACTIVE
        self.fields["fornecedor"].widget = FornecedorAutocompleteWidget()

    class Meta:
        model = NotaFiscal
        fields = [
            "numero",
            "serie",
            "tipo",
            "status",
            "data_emissao",
            "data_recebimento",
            "data_liquidacao",
            "data_pagamento",
            "fornecedor",
            "secretaria_atual",
            "secretaria_origem",
            "despesa",
            "empenho",
            "valor_empenho",
            "valor_empenhado",
            "valor",
            "numero_processo_betha",
            "numero_solicitacao_fornecimento_sf",
            "observacoes",
        ]
        labels = {
            "data_recebimento": "Data de recebimento da nota fiscal na SECON",
            "numero_processo_betha": "Número do processo no Betha",
            "numero_solicitacao_fornecimento_sf": "Número da Solicitação de Fornecimento - SF",
            "valor": "Valor Total da Nota Fiscal",
            "valor_empenho": "Valor empenho",
            "valor_empenhado": "Valor Empenhado",
            "data_liquidacao": "Data de Liquidação",
            "data_pagamento": "Data de Pagamento",
        }


class TicketForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Ticket
        fields = [
            "numero_ticket",
            "placa_veiculo",
            "data",
            "horario",
            "peso_kg",
            "secretaria",
        ]


class MovimentacaoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Movimentacao
        fields = [
            "nota_fiscal",
            "ticket",
            "secretaria_origem",
            "secretaria_destino",
            "servidor",
            "data_movimentacao",
            "tipo_movimentacao",
            "status_anterior",
            "status_novo",
            "observacao",
        ]


class TicketImportForm(SpreadsheetImportForm):
    pass
