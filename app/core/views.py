from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Sum
from django.db.utils import OperationalError
from django.http import JsonResponse
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.apps import apps
from collections import defaultdict
from core.permissions import require_roles, can_delete_records
from documentos.status_flow import run_status_automation


def _status_meta(raw_status, choices=None):
    value = str(raw_status or "").strip()
    normalized = value.lower()

    label = value
    if choices:
        label = dict(choices).get(value, value)

    tone_map = {
        "recebida": "green",
        "recebido": "green",
        "encaminhada": "blue",
        "encaminhado": "blue",
        "em_analise": "amber",
        "em análise": "amber",
        "liquidada": "teal",
        "liquidado": "teal",
        "aguardando_pagamento": "orange",
        "aguardando pagamento": "orange",
        "paga": "green",
        "pago": "green",
        "devolvida": "red",
        "devolvido": "red",
        "cancelada": "slate",
        "cancelado": "slate",
    }
    tone = tone_map.get(normalized)
    if tone:
        return {"label": label, "tone": tone}
    return {"label": label, "tone": "muted"}


@login_required
def dashboard(request):
    context = {
        "total_nfs": 0,
        "pendentes": 0,
        "encaminhadas": 0,
        "devolvidas": 0,
        "valor_total": 0,
        "secretarias": 0,
        "fornecedores": 0,
        "recentes": [],
    }
    try:
        from documentos.models import NotaFiscal, NotaFiscalStatusHistorico
        from cadastros.models import Secretaria, Fornecedor

        run_status_automation()

        context["total_nfs"] = NotaFiscal.objects.count()
        context["pendentes"] = NotaFiscal.objects.filter(status=NotaFiscal.STATUS_EM_ANALISE).count()
        context["encaminhadas"] = NotaFiscal.objects.filter(status=NotaFiscal.STATUS_ENCAMINHADA).count()
        context["devolvidas"] = NotaFiscal.objects.filter(status=NotaFiscal.STATUS_DEVOLVIDA).count()
        context["valor_total"] = (
            NotaFiscal.objects.aggregate(total=Sum("valor"))
            .get("total")
            or 0
        )
        context["secretarias"] = Secretaria.objects.count()
        context["fornecedores"] = Fornecedor.objects.count()
        recentes = list(
            NotaFiscal.objects.select_related("fornecedor")
            .order_by("-created_at")[:5]
        )
        context["recentes"] = recentes

        nf_ids = [nf.id for nf in recentes]
        movimentacoes_por_nota = defaultdict(list)
        status_atual_por_nota = {}
        if nf_ids:
            movimentos = (
                NotaFiscalStatusHistorico.objects.select_related("alterado_por")
                .filter(nota_fiscal_id__in=nf_ids)
                .order_by("-data_mudanca")
            )
            for mov in movimentos:
                anterior = _status_meta(mov.status_anterior, choices=NotaFiscal.STATUS_CHOICES) if mov.status_anterior else None
                novo = _status_meta(mov.status_novo, choices=NotaFiscal.STATUS_CHOICES)
                if mov.nota_fiscal_id not in status_atual_por_nota:
                    status_atual_por_nota[mov.nota_fiscal_id] = mov.data_mudanca
                movimentacoes_por_nota[mov.nota_fiscal_id].append(
                    {
                        "data_movimentacao": mov.data_mudanca,
                        "status_anterior_label": anterior["label"] if anterior else "",
                        "status_anterior_tone": anterior["tone"] if anterior else "muted",
                        "status_novo_label": novo["label"],
                        "status_novo_tone": novo["tone"],
                        "has_previous": bool(anterior),
                        "tipo_movimentacao": "Mudança automática" if mov.origem == "automatica" else "Mudança manual",
                        "responsavel": mov.alterado_por.get_full_name() if mov.alterado_por else "Sistema",
                    }
                )

        recentes_cards = []
        for nf in recentes:
            atual = _status_meta(nf.status, choices=NotaFiscal.STATUS_CHOICES)
            recentes_cards.append(
                {
                    "nota": nf,
                    "status_label": atual["label"],
                    "status_tone": atual["tone"],
                    "status_data": status_atual_por_nota.get(nf.id),
                    "movimentacoes": movimentacoes_por_nota.get(nf.id, []),
                }
            )
        context["recentes_cards"] = recentes_cards
        context["status_choices"] = NotaFiscal.STATUS_CHOICES_ACTIVE
    except (OperationalError, Exception):
        pass

    return render(request, "dashboard.html", context)


@login_required
def consulta_documentos(request):
    termo = request.GET.get("q", "").strip()
    nfs = []
    tickets = []
    if termo:
        from documentos.models import NotaFiscal, Ticket
        nfs = NotaFiscal.objects.filter(numero__icontains=termo)[:20]
        tickets = Ticket.objects.filter(placa_veiculo__icontains=termo)[:20]
    return render(request, "consulta_documentos.html", {"termo": termo, "nfs": nfs, "tickets": tickets})


@login_required
@require_roles("ADMIN")
def backup_page(request):
    labels = [
        "cadastros.Secretaria",
        "cadastros.Servidor",
        "cadastros.Fornecedor",
        "cadastros.Despesa",
        "cadastros.Empenho",
        "cadastros.Versao",
        "documentos.NotaFiscal",
        "documentos.Ticket",
        "documentos.Movimentacao",
        "controle.ControleInterno",
    ]
    cards = []
    for label in labels:
        model = apps.get_model(label)
        cards.append({"label": label, "count": model.objects.count()})
    return render(request, "backup/backup_page.html", {"cards": cards})


@login_required
@require_roles("ADMIN")
def backup_export(request):
    labels = request.GET.getlist("labels")
    if not labels:
        labels = [
            "cadastros.Secretaria",
            "cadastros.Servidor",
            "cadastros.Fornecedor",
            "cadastros.Despesa",
            "cadastros.Empenho",
            "cadastros.Versao",
            "documentos.NotaFiscal",
            "documentos.Ticket",
            "documentos.Movimentacao",
            "controle.ControleInterno",
            "auditoria.HistoricoAlteracao",
        ]
    data = {}
    for label in labels:
        model = apps.get_model(label)
        data[label] = list(model.objects.all().values())
    return JsonResponse(data, safe=False)


DELETE_TARGETS = {
    "nota-fiscal": {"model": "documentos.NotaFiscal", "redirect": "/documentos/notas/"},
    "ticket": {"model": "documentos.Ticket", "redirect": "/documentos/tickets/"},
    "movimentacao": {"model": "documentos.Movimentacao", "redirect": "/documentos/movimentacoes/"},
    "controle": {"model": "controle.ControleInterno", "redirect": "/controle/"},
    "secretaria": {"model": "cadastros.Secretaria", "redirect": "/cadastros/secretarias/"},
    "servidor": {"model": "cadastros.Servidor", "redirect": "/cadastros/servidores/"},
    "fornecedor": {"model": "cadastros.Fornecedor", "redirect": "/cadastros/fornecedores/"},
    "empenho": {"model": "cadastros.Empenho", "redirect": "/cadastros/empenhos/"},
    "despesa": {"model": "cadastros.Despesa", "redirect": "/cadastros/despesas/"},
    "versao": {"model": "cadastros.Versao", "redirect": "/cadastros/versoes/"},
}


@login_required
@require_roles("ADMIN")
def delete_record(request, resource, pk):
    if request.method != "POST":
        return redirect("dashboard")
    if not can_delete_records(request.user):
        messages.error(request, "Você não tem permissão para excluir registros.")
        return redirect("dashboard")

    target = DELETE_TARGETS.get(resource)
    if not target:
        messages.error(request, "Recurso inválido para exclusão.")
        return redirect("dashboard")

    model = apps.get_model(target["model"])
    item = get_object_or_404(model, pk=pk)
    item.delete()
    messages.success(request, "Registro excluído com sucesso.")
    return redirect(target["redirect"])
