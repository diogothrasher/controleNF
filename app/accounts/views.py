from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views, logout
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.db.models import Q
from core.permissions import require_roles, can_delete_records
from .models import User
from .forms import UserCreateForm, UserUpdateForm


class LoginView(auth_views.LoginView):
    template_name = "auth/login.html"


class LogoutView(auth_views.LogoutView):
    http_method_names = ["get", "post"]
    next_page = "/accounts/login/"

    def get_next_page(self):
        return "/accounts/login/"


def logout_view(request):
    if request.method not in {"GET", "POST"}:
        return redirect("login")
    logout(request)
    return redirect("/accounts/login/")


@login_required
@require_roles("ADMIN")
def usuarios_list(request):
    q = request.GET.get("q", "").strip()
    users = User.objects.all().order_by("username")
    if q:
        users = users.filter(
            Q(username__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
        )
    return render(
        request,
        "accounts/usuarios_list.html",
        {"usuarios": users, "q": q, "can_delete_records": can_delete_records(request.user)},
    )


@login_required
@require_roles("ADMIN")
def usuarios_create(request):
    if request.method == "POST":
        form = UserCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Usuário criado com sucesso.")
            return redirect("usuarios_list")
    else:
        form = UserCreateForm()
    return render(request, "accounts/usuarios_form.html", {"form": form, "titulo": "Novo Usuário"})


@login_required
@require_roles("ADMIN")
def usuarios_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Usuário atualizado com sucesso.")
            return redirect("usuarios_list")
    else:
        form = UserUpdateForm(instance=user)
    return render(request, "accounts/usuarios_form.html", {"form": form, "titulo": "Editar Usuário"})


@login_required
@require_roles("ADMIN")
def usuarios_delete(request, pk):
    if request.method != "POST":
        return redirect("usuarios_list")
    if not can_delete_records(request.user):
        messages.error(request, "Você não tem permissão para excluir usuários.")
        return redirect("usuarios_list")
    if request.user.pk == pk:
        messages.error(request, "Você não pode excluir o próprio usuário.")
        return redirect("usuarios_list")
    user = get_object_or_404(User, pk=pk)
    user.delete()
    messages.success(request, "Usuário excluído com sucesso.")
    return redirect("usuarios_list")
