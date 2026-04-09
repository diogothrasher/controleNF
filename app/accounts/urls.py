from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("usuarios/", views.usuarios_list, name="usuarios_list"),
    path("usuarios/novo/", views.usuarios_create, name="usuarios_create"),
    path("usuarios/<int:pk>/editar/", views.usuarios_edit, name="usuarios_edit"),
    path("usuarios/<int:pk>/excluir/", views.usuarios_delete, name="usuarios_delete"),
]
