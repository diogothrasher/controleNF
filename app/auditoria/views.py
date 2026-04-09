from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
from core.permissions import require_roles
from .models import HistoricoAlteracao


@login_required
@require_roles("ADMIN", "SECON")
def historico_list(request):
    q = request.GET.get("q", "").strip()
    qs = HistoricoAlteracao.objects.select_related("usuario").all()
    if q:
        qs = qs.filter(
            Q(tabela_afetada__icontains=q)
            | Q(campo_afetado__icontains=q)
            | Q(valor_anterior__icontains=q)
            | Q(valor_novo__icontains=q)
            | Q(usuario__username__icontains=q)
        )
    return render(request, "auditoria/historico_list.html", {"historicos": qs, "q": q})
