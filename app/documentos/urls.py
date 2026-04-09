from django.urls import path
from . import views

urlpatterns = [
    path("notas/", views.notas_list, name="notas_list"),
    path("notas/novo/", views.notas_create, name="notas_create"),
    path("notas/<int:pk>/editar/", views.notas_edit, name="notas_edit"),
    path("notas/<int:pk>/status/", views.notas_update_status, name="notas_update_status"),
    path("tickets/", views.tickets_list, name="tickets_list"),
    path("tickets/importar/", views.tickets_import, name="tickets_import"),
    path("tickets/novo/", views.tickets_create, name="tickets_create"),
    path("tickets/<int:pk>/editar/", views.tickets_edit, name="tickets_edit"),
    path("movimentacoes/", views.movimentacoes_list, name="movimentacoes_list"),
    path("movimentacoes/novo/", views.movimentacoes_create, name="movimentacoes_create"),
    path("movimentacoes/<int:pk>/editar/", views.movimentacoes_edit, name="movimentacoes_edit"),
]
