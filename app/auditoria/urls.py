from django.urls import path
from . import views

urlpatterns = [
    path("", views.historico_list, name="auditoria_list"),
]
