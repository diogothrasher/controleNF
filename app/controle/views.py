from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from core.permissions import require_roles
from core.htmx import is_htmx, htmx_redirect
from .models import ControleInterno
from .forms import ControleInternoForm


def _render_form(request, form, titulo):
    if is_htmx(request):
        return render(request, "partials/form_modal.html", {"form": form, "titulo": titulo, "action": request.path})
    return render(request, "controle/form_base.html", {"form": form, "titulo": titulo})


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def controle_list(request):
    status = request.GET.get("status", "").strip()
    q = request.GET.get("q", "").strip()
    qs = ControleInterno.objects.select_related("nota_fiscal", "ticket").all().order_by("-created_at")
    if status:
        qs = qs.filter(status_analise=status)
    if q:
        qs = qs.filter(Q(nota_fiscal__numero__icontains=q) | Q(ticket__placa_veiculo__icontains=q))
    counts = {
        "aguardando": ControleInterno.objects.filter(status_analise=ControleInterno.STATUS_AGUARDANDO).count(),
        "analise": ControleInterno.objects.filter(status_analise=ControleInterno.STATUS_ANALISE).count(),
        "finalizado": ControleInterno.objects.filter(status_analise=ControleInterno.STATUS_FINALIZADO).count(),
    }
    return render(request, "controle/controle_list.html", {"registros": qs, "status": status, "q": q, "counts": counts})


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def controle_create(request):
    if request.method == "POST":
        form = ControleInternoForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/controle/")
            return redirect("controle_list")
    else:
        form = ControleInternoForm()
    return _render_form(request, form, "Registrar Entrada")


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def controle_edit(request, pk):
    item = get_object_or_404(ControleInterno, pk=pk)
    if request.method == "POST":
        form = ControleInternoForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/controle/")
            return redirect("controle_list")
    else:
        form = ControleInternoForm(instance=item)
    return _render_form(request, form, "Editar Controle Interno")
