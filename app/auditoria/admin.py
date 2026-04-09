from django.contrib import admin
from .models import HistoricoAlteracao

@admin.register(HistoricoAlteracao)
class HistoricoAdmin(admin.ModelAdmin):
    readonly_fields = ["tabela_afetada", "campo_afetado", "id_registro", "valor_anterior", "valor_novo", "data_alteracao", "usuario"]
    list_display = ("tabela_afetada", "campo_afetado", "id_registro", "data_alteracao", "usuario")
