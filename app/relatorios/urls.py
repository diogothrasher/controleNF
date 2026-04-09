from django.urls import path
from . import views

urlpatterns = [
    path("", views.relatorio_notas, name="relatorio_notas"),
    path("tickets/", views.relatorio_tickets, name="relatorio_tickets"),
    path("movimentacoes/", views.relatorio_movimentacoes, name="relatorio_movimentacoes"),
]
