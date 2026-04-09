from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("consulta/", views.consulta_documentos, name="consulta_documentos"),
    path("backup/", views.backup_page, name="backup_page"),
    path("backup/export/", views.backup_export, name="backup_export"),
    path("excluir/<str:resource>/<int:pk>/", views.delete_record, name="delete_record"),
]
