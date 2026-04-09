import re
import unicodedata
from datetime import datetime
from decimal import Decimal, InvalidOperation
from collections import defaultdict

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum, OuterRef, Subquery
from django.shortcuts import render, redirect, get_object_or_404
from cadastros.models import Secretaria
from core.permissions import require_roles
from core.htmx import is_htmx, htmx_redirect
from .models import NotaFiscal, Ticket, Movimentacao, NotaFiscalStatusHistorico
from .forms import NotaFiscalForm, TicketForm, MovimentacaoForm, TicketImportForm
from .status_flow import (
    ensure_initial_history_for_note,
    run_status_automation,
    update_note_status,
)


def _render_form(request, form, titulo):
    if is_htmx(request):
        return render(request, "partials/form_modal.html", {"form": form, "titulo": titulo, "action": request.path})
    return render(request, "documentos/form_base.html", {"form": form, "titulo": titulo})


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
        "devolvida": "red",
        "devolvido": "red",
        "liquidada": "teal",
        "liquidado": "teal",
        "aguardando_pagamento": "orange",
        "aguardando pagamento": "orange",
        "paga": "green",
        "pago": "green",
        "cancelada": "slate",
        "cancelado": "slate",
    }
    tone = tone_map.get(normalized, "muted")
    return {"label": label, "tone": tone}


def _normalize_header(value):
    normalized = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode("ascii")
    normalized = normalized.lower().strip()
    normalized = re.sub(r"[^a-z0-9]+", "_", normalized)
    return normalized.strip("_")


def _find_best_header_row(dataframe, max_scan_rows=20):
    header_tokens = {"numero_ticket", "placa_veiculo", "data", "horario", "peso_kg", "secretaria_id"}
    best_idx = 0
    best_score = -1
    scan_limit = min(max_scan_rows, len(dataframe.index))
    for i in range(scan_limit):
        row_values = dataframe.iloc[i].tolist()
        normalized = {_normalize_header(v) for v in row_values if v not in (None, "")}
        score = len(normalized.intersection(header_tokens))
        if score > best_score:
            best_score = score
            best_idx = i
    return best_idx


def _parse_int(raw_value, field_name, required=True):
    if raw_value is None or str(raw_value).strip() == "":
        if required:
            raise ValueError(f"campo '{field_name}' vazio")
        return None
    raw_str = str(raw_value).strip()
    match = re.search(r"\d+", raw_str)
    if match:
        return int(match.group(0))
    try:
        return int(float(raw_str.replace(",", ".")))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"valor inválido para '{field_name}': {raw_value}") from exc


def _parse_decimal(raw_value, field_name):
    if raw_value is None or str(raw_value).strip() == "":
        raise ValueError(f"campo '{field_name}' vazio")
    normalized = str(raw_value).strip().replace(" ", "").replace("R$", "").replace("r$", "")
    if "," in normalized and "." in normalized:
        normalized = normalized.replace(".", "").replace(",", ".")
    elif "," in normalized:
        normalized = normalized.replace(",", ".")
    try:
        return Decimal(normalized)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"valor inválido para '{field_name}': {raw_value}") from exc


def _parse_date(raw_value, field_name):
    value = "" if raw_value is None else str(raw_value).strip()
    if not value:
        raise ValueError(f"campo '{field_name}' vazio")
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"data inválida para '{field_name}': {raw_value}")


def _parse_time(raw_value, field_name):
    value = "" if raw_value is None else str(raw_value).strip()
    if not value:
        raise ValueError(f"campo '{field_name}' vazio")
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(value, fmt).time()
        except ValueError:
            continue
    raise ValueError(f"horário inválido para '{field_name}': {raw_value}")


def _read_spreadsheet(uploaded_file, sheet_name):
    extension = (uploaded_file.name.rsplit(".", 1)[-1] if "." in uploaded_file.name else "").lower()
    if extension not in {"xls", "xlsx", "ods", "csv", "tsv"}:
        raise ValueError("Formato não suportado.")

    try:
        import pandas as pd
    except ModuleNotFoundError as exc:
        raise ValueError("Dependência 'pandas' não instalada no ambiente.") from exc

    if extension == "csv":
        raw_df = pd.read_csv(uploaded_file, dtype=str, header=None)
    elif extension == "tsv":
        raw_df = pd.read_csv(uploaded_file, sep="\t", dtype=str, header=None)
    else:
        params = {"dtype": str}
        if sheet_name:
            params["sheet_name"] = sheet_name
        raw_df = pd.read_excel(uploaded_file, header=None, **params)

    header_idx = _find_best_header_row(raw_df)
    headers = [_normalize_header(col) for col in raw_df.iloc[header_idx].tolist()]
    dataframe = raw_df.iloc[header_idx + 1 :].copy()
    dataframe.columns = headers
    dataframe = dataframe.dropna(axis=0, how="all")
    if dataframe.empty:
        raise ValueError("A planilha está vazia.")
    return dataframe.where(~dataframe.isna(), None).to_dict(orient="records")


def _validate_required_headers(rows, required_headers):
    if not rows:
        raise ValueError("A planilha não possui linhas de dados.")
    available = set(rows[0].keys())
    missing = [header for header in required_headers if header not in available]
    if missing:
        raise ValueError(f"Cabeçalhos obrigatórios ausentes: {', '.join(missing)}")


def _resolve_secretaria_by_id(raw_value):
    secretaria_id = _parse_int(raw_value, "secretaria_id")
    secretaria = Secretaria.objects.filter(pk=secretaria_id).first()
    if not secretaria:
        raise ValueError(f"secretaria_id não encontrada: {secretaria_id}")
    return secretaria


def _apply_import_result_messages(request, created, updated, errors):
    if created or updated:
        messages.success(request, f"Importação concluída. Criados: {created}. Atualizados: {updated}.")
    if errors:
        preview = "; ".join(errors[:5])
        extra = "" if len(errors) <= 5 else f" (+{len(errors) - 5} erros)"
        messages.error(request, f"Falhas na importação: {preview}{extra}")
    elif not created and not updated:
        messages.warning(request, "Nenhum registro foi importado.")


def _import_tickets_rows(rows):
    required_headers = ["placa_veiculo", "data", "horario", "peso_kg", "secretaria_id"]
    _validate_required_headers(rows, required_headers)

    created = 0
    updated = 0
    errors = []
    for index, row in enumerate(rows, start=2):
        try:
            placa = str(row.get("placa_veiculo") or "").strip()
            if not placa:
                raise ValueError("campo 'placa_veiculo' vazio")
            data = _parse_date(row.get("data"), "data")
            horario = _parse_time(row.get("horario"), "horario")
            secretaria = _resolve_secretaria_by_id(row.get("secretaria_id"))
            defaults = {
                "numero_ticket": _parse_int(row.get("numero_ticket"), "numero_ticket", required=False),
                "peso_kg": _parse_decimal(row.get("peso_kg"), "peso_kg"),
                "secretaria": secretaria,
            }
            _, was_created = Ticket.objects.update_or_create(
                placa_veiculo=placa,
                data=data,
                horario=horario,
                defaults=defaults,
            )
            if was_created:
                created += 1
            else:
                updated += 1
        except Exception as exc:
            errors.append(f"Linha {index}: {exc}")
    return created, updated, errors


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def notas_list(request):
    run_status_automation()
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    data_ini = request.GET.get("data_ini", "").strip()
    data_fim = request.GET.get("data_fim", "").strip()
    active_status_values = {value for value, _ in NotaFiscal.STATUS_CHOICES_ACTIVE}
    latest_status_change = NotaFiscalStatusHistorico.objects.filter(
        nota_fiscal_id=OuterRef("pk")
    ).order_by("-data_mudanca")
    qs = (
        NotaFiscal.objects.select_related("fornecedor", "secretaria_atual")
        .annotate(status_alterado_em=Subquery(latest_status_change.values("data_mudanca")[:1]))
        .all()
        .order_by("-created_at")
    )
    if q:
        qs = qs.filter(
            Q(numero__icontains=q)
            | Q(fornecedor__razao_social__icontains=q)
            | Q(numero_processo_betha__icontains=q)
            | Q(fornecedor__cnpj_cpf__icontains=q)
        )
    if status in active_status_values:
        qs = qs.filter(status=status)
    if data_ini:
        qs = qs.filter(data_emissao__gte=data_ini)
    if data_fim:
        qs = qs.filter(data_emissao__lte=data_fim)
    notas = list(qs)
    nota_ids = [nota.id for nota in notas]
    historico_por_nota = defaultdict(list)
    if nota_ids:
        historicos = (
            NotaFiscalStatusHistorico.objects.select_related("alterado_por")
            .filter(nota_fiscal_id__in=nota_ids)
            .order_by("-data_mudanca")
        )
        for item in historicos:
            anterior = _status_meta(item.status_anterior, choices=NotaFiscal.STATUS_CHOICES) if item.status_anterior else None
            novo = _status_meta(item.status_novo, choices=NotaFiscal.STATUS_CHOICES)
            historico_por_nota[item.nota_fiscal_id].append(
                {
                    "data_mudanca": item.data_mudanca,
                    "status_anterior_label": anterior["label"] if anterior else "",
                    "status_anterior_tone": anterior["tone"] if anterior else "muted",
                    "status_novo_label": novo["label"],
                    "status_novo_tone": novo["tone"],
                    "has_previous": bool(anterior),
                    "tipo_movimentacao": "Mudança automática" if item.origem == "automatica" else "Mudança manual",
                    "responsavel": item.alterado_por.get_full_name() if item.alterado_por else "Sistema",
                }
            )

    notas_cards = [
        {
            "nota": nota,
            "historico": historico_por_nota.get(nota.id, []),
        }
        for nota in notas
    ]

    return render(
        request,
        "documentos/notas_list.html",
        {
            "notas_cards": notas_cards,
            "q": q,
            "status": status,
            "data_ini": data_ini,
            "data_fim": data_fim,
            "status_choices": NotaFiscal.STATUS_CHOICES_ACTIVE,
        },
    )


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def notas_create(request):
    if request.method == "POST":
        form = NotaFiscalForm(request.POST)
        if form.is_valid():
            item = form.save()
            ensure_initial_history_for_note(item, changed_by=request.user)
            if is_htmx(request):
                return htmx_redirect("/documentos/notas/")
            return redirect("notas_list")
    else:
        form = NotaFiscalForm()
    return _render_form(request, form, "Nova Nota Fiscal")


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def notas_edit(request, pk):
    item = get_object_or_404(NotaFiscal, pk=pk)
    if request.method == "POST":
        old_status = item.status
        form = NotaFiscalForm(request.POST, instance=item)
        if form.is_valid():
            saved_item = form.save()
            ensure_initial_history_for_note(saved_item, changed_by=request.user)
            if old_status != saved_item.status:
                NotaFiscalStatusHistorico.objects.create(
                    nota_fiscal=saved_item,
                    status_anterior=old_status,
                    status_novo=saved_item.status,
                    alterado_por=request.user,
                )
            if is_htmx(request):
                return htmx_redirect("/documentos/notas/")
            return redirect("notas_list")
    else:
        form = NotaFiscalForm(instance=item)
    return _render_form(request, form, "Editar Nota Fiscal")


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def tickets_list(request):
    q = request.GET.get("q", "").strip()
    qs = Ticket.objects.select_related("secretaria").all().order_by("-data", "-horario")
    if q:
        qs = qs.filter(Q(placa_veiculo__icontains=q) | Q(numero_ticket__icontains=q))
    total_peso = qs.aggregate(total=Sum("peso_kg")).get("total") or 0
    return render(request, "documentos/tickets_list.html", {"tickets": qs, "q": q, "total_peso": total_peso})


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def notas_update_status(request, pk):
    if request.method != "POST":
        return redirect("notas_list")

    nota = get_object_or_404(NotaFiscal, pk=pk)
    ensure_initial_history_for_note(nota)

    new_status = (request.POST.get("status") or "").strip()
    status_values = {value for value, _ in NotaFiscal.STATUS_CHOICES_ACTIVE}
    if new_status not in status_values:
        messages.error(request, "Status inválido para atualização.")
    else:
        changed = update_note_status(nota, new_status, changed_by=request.user)
        if changed:
            messages.success(request, "Status da nota atualizado com sucesso.")
        else:
            messages.info(request, "A nota já estava com esse status.")

    next_url = (request.POST.get("next") or "").strip()
    if next_url.startswith("/"):
        return redirect(next_url)
    return redirect("notas_list")


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def tickets_create(request):
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/documentos/tickets/")
            return redirect("tickets_list")
    else:
        form = TicketForm()
    return _render_form(request, form, "Novo Ticket")


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def tickets_edit(request, pk):
    item = get_object_or_404(Ticket, pk=pk)
    if request.method == "POST":
        form = TicketForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/documentos/tickets/")
            return redirect("tickets_list")
    else:
        form = TicketForm(instance=item)
    return _render_form(request, form, "Editar Ticket")


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def tickets_import(request):
    if request.method == "POST":
        form = TicketImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                rows = _read_spreadsheet(form.cleaned_data["arquivo"], form.cleaned_data["aba"].strip())
                created, updated, errors = _import_tickets_rows(rows)
                _apply_import_result_messages(request, created, updated, errors)
                return redirect("tickets_list")
            except Exception as exc:
                messages.error(request, f"Não foi possível importar a planilha: {exc}")
    else:
        form = TicketImportForm()
    return render(
        request,
        "cadastros/import_page.html",
        {
            "form": form,
            "title": "Importar Tickets",
            "subtitle": "Envie planilha no layout padronizado para criar/atualizar registros",
            "back_url": "/documentos/tickets/",
            "required_columns": ["placa_veiculo", "data", "horario", "peso_kg", "secretaria_id"],
            "optional_columns": ["numero_ticket"],
        },
    )


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def movimentacoes_list(request):
    q = request.GET.get("q", "").strip()
    qs = Movimentacao.objects.select_related("nota_fiscal", "ticket").all().order_by("-data_movimentacao")
    if q:
        qs = qs.filter(Q(nota_fiscal__numero__icontains=q) | Q(ticket__placa_veiculo__icontains=q))
    return render(request, "documentos/movimentacoes_list.html", {"movimentacoes": qs, "q": q})


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def movimentacoes_create(request):
    if request.method == "POST":
        form = MovimentacaoForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/documentos/movimentacoes/")
            return redirect("movimentacoes_list")
    else:
        form = MovimentacaoForm()
    return _render_form(request, form, "Nova Movimentação")


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def movimentacoes_edit(request, pk):
    item = get_object_or_404(Movimentacao, pk=pk)
    if request.method == "POST":
        form = MovimentacaoForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/documentos/movimentacoes/")
            return redirect("movimentacoes_list")
    else:
        form = MovimentacaoForm(instance=item)
    return _render_form(request, form, "Editar Movimentação")
