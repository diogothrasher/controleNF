from django.contrib import admin
from .models import Secretaria, Servidor, Fornecedor, Despesa, Empenho, Versao

admin.site.register(Secretaria)
admin.site.register(Servidor)
admin.site.register(Fornecedor)
admin.site.register(Despesa)
admin.site.register(Empenho)
admin.site.register(Versao)
