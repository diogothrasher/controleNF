from django.urls import path
from . import views

urlpatterns = [
    path("", views.controle_list, name="controle_list"),
    path("novo/", views.controle_create, name="controle_create"),
    path("<int:pk>/editar/", views.controle_edit, name="controle_edit"),
]
