from django.contrib import admin
from .models import NotaFiscal, Ticket, Movimentacao

admin.site.register(NotaFiscal)
admin.site.register(Ticket)
admin.site.register(Movimentacao)
