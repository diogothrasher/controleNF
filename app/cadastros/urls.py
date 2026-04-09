from django.urls import path
from . import views

urlpatterns = [
    path("secretarias/", views.secretarias_list, name="secretarias_list"),
    path("secretarias/importar/", views.secretarias_import, name="secretarias_import"),
    path("secretarias/novo/", views.secretarias_create, name="secretarias_create"),
    path("secretarias/<int:pk>/editar/", views.secretarias_edit, name="secretarias_edit"),
    path("servidores/", views.servidores_list, name="servidores_list"),
    path("servidores/importar/", views.servidores_import, name="servidores_import"),
    path("servidores/novo/", views.servidores_create, name="servidores_create"),
    path("servidores/<int:pk>/editar/", views.servidores_edit, name="servidores_edit"),
    path("fornecedores/buscar/", views.fornecedores_buscar, name="fornecedores_buscar"),
    path("fornecedores/", views.fornecedores_list, name="fornecedores_list"),
    path("fornecedores/importar/", views.fornecedores_import, name="fornecedores_import"),
    path("fornecedores/novo/", views.fornecedores_create, name="fornecedores_create"),
    path("fornecedores/<int:pk>/editar/", views.fornecedores_edit, name="fornecedores_edit"),
    path("empenhos/", views.empenhos_list, name="empenhos_list"),
    path("empenhos/importar/", views.empenhos_import, name="empenhos_import"),
    path("empenhos/novo/", views.empenhos_create, name="empenhos_create"),
    path("empenhos/<int:pk>/editar/", views.empenhos_edit, name="empenhos_edit"),
    path("despesas/", views.despesas_list, name="despesas_list"),
    path("despesas/importar/", views.despesas_import, name="despesas_import"),
    path("despesas/novo/", views.despesas_create, name="despesas_create"),
    path("despesas/<int:pk>/editar/", views.despesas_edit, name="despesas_edit"),
    path("versoes/", views.versoes_list, name="versoes_list"),
    path("versoes/novo/", views.versoes_create, name="versoes_create"),
    path("versoes/<int:pk>/editar/", views.versoes_edit, name="versoes_edit"),
]
