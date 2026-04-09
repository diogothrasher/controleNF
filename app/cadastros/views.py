import re
import unicodedata
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from core.permissions import require_roles
from core.htmx import is_htmx, htmx_redirect
from .models import Secretaria, Servidor, Fornecedor, Despesa, Empenho, Versao
from .forms import (
    SecretariaForm,
    ServidorForm,
    FornecedorForm,
    DespesaForm,
    EmpenhoForm,
    EmpenhoImportForm,
    SpreadsheetImportForm,
    VersaoForm,
)


def _render_form(request, form, titulo):
    if is_htmx(request):
        return render(request, "partials/form_modal.html", {"form": form, "titulo": titulo, "action": request.path})
    return render(request, "cadastros/form_base.html", {"form": form, "titulo": titulo})


def _normalize_header(value):
    normalized = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode("ascii")
    normalized = normalized.lower().strip()
    normalized = re.sub(r"[^a-z0-9]+", "_", normalized)
    return normalized.strip("_")


def _normalize_cnpj(value):
    """Remove máscara do CNPJ preservando letras (suporte ao formato alfanumérico)."""
    from core.cnpj_utils import normalize_cnpj
    return normalize_cnpj(value)


def _find_best_header_row(dataframe, max_scan_rows=20):
    header_tokens = {
        "numero_empenho",
        "empenho",
        "numero",
        "numero_despesa",
        "despesa",
        "valor_empenho",
        "valor",
        "dotacao",
        "elemento_despesa",
        "elemento",
        "fonte_recurso",
        "fonte",
        "secretaria",
        "sigla_secretaria",
        "fornecedor",
        "razao_social",
        "cnpj_cpf",
        "cnpj",
        "cpf",
        "credor",
        "favorecido",
        "status",
        "situacao",
    }

    best_idx = None
    best_score = -1
    scan_limit = min(max_scan_rows, len(dataframe.index))
    for i in range(scan_limit):
        row_values = dataframe.iloc[i].tolist()
        normalized = {_normalize_header(v) for v in row_values if v not in (None, "")}
        score = len(normalized.intersection(header_tokens))
        if score > best_score:
            best_score = score
            best_idx = i

    if best_idx is None or best_score < 2:
        return 0
    return best_idx


def _parse_int(raw_value, field_name):
    if raw_value is None or str(raw_value).strip() == "":
        raise ValueError(f"campo '{field_name}' vazio")
    raw_str = str(raw_value).strip()
    match = re.search(r"\d+", raw_str)
    if match:
        return int(match.group(0))
    try:
        return int(float(raw_str.replace(",", ".")))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"valor inválido para '{field_name}': {raw_value}") from exc


def _parse_decimal(raw_value, field_name, required=False):
    if raw_value is None or str(raw_value).strip() == "":
        if required:
            raise ValueError(f"campo '{field_name}' vazio")
        return None
    normalized = str(raw_value).strip().replace(" ", "").replace("R$", "").replace("r$", "")
    if "," in normalized and "." in normalized:
        normalized = normalized.replace(".", "").replace(",", ".")
    elif "," in normalized:
        normalized = normalized.replace(",", ".")
    try:
        return Decimal(normalized)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"valor inválido para '{field_name}': {raw_value}") from exc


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

    if dataframe.empty:
        raise ValueError("A planilha está vazia.")

    dataframe = dataframe.dropna(axis=0, how="all")
    return dataframe.where(~dataframe.isna(), None).to_dict(orient="records")


def _resolve_secretaria(secretaria_value):
    if secretaria_value is None or str(secretaria_value).strip() == "":
        raise ValueError("campo 'secretaria' vazio")

    value = str(secretaria_value).strip()
    if value.isdigit():
        secretaria = Secretaria.objects.filter(pk=int(value)).first()
        if secretaria:
            return secretaria

    secretaria = Secretaria.objects.filter(sigla__iexact=value).first()
    if secretaria:
        return secretaria

    secretaria = Secretaria.objects.filter(nome__iexact=value).first()
    if secretaria:
        return secretaria

    raise ValueError(f"secretaria não encontrada: {secretaria_value}")


def _resolve_fornecedor(fornecedor_value):
    if fornecedor_value is None or str(fornecedor_value).strip() == "":
        raise ValueError("campo 'fornecedor' vazio")

    value = str(fornecedor_value).strip()
    if value.isdigit():
        fornecedor = Fornecedor.objects.filter(pk=int(value)).first()
        if fornecedor:
            return fornecedor

    normalized = _normalize_cnpj(value)
    if normalized:
        fornecedor = Fornecedor.objects.filter(cnpj_cpf=normalized).first()
        if fornecedor:
            return fornecedor

    fornecedor = Fornecedor.objects.filter(cnpj_cpf=value).first()
    if fornecedor:
        return fornecedor

    fornecedor = Fornecedor.objects.filter(razao_social__iexact=value).first()
    if fornecedor:
        return fornecedor

    raise ValueError(f"fornecedor não encontrado: {fornecedor_value}")


def _parse_status(raw_status):
    if raw_status is None or str(raw_status).strip() == "":
        return Empenho.STATUS_ATIVO

    status = _normalize_header(raw_status)
    accepted = {
        "ativo": Empenho.STATUS_ATIVO,
        "anulado": Empenho.STATUS_ANULADO,
        "encerrado": Empenho.STATUS_ENCERRADO,
    }
    if status not in accepted:
        raise ValueError(f"status inválido: {raw_status}")
    return accepted[status]


def _extract_value(row, aliases):
    for alias in aliases:
        if alias in row:
            return row.get(alias)
    return None


def _text_value(raw_value, required=False, field_name=None):
    value = "" if raw_value is None else str(raw_value).strip()
    if required and not value:
        raise ValueError(f"campo '{field_name}' vazio")
    return value


def _parse_bool(raw_value, default=True):
    if raw_value is None or str(raw_value).strip() == "":
        return default
    value = _normalize_header(raw_value)
    if value in {"1", "true", "sim", "s", "yes", "y", "ativo", "ativa"}:
        return True
    if value in {"0", "false", "nao", "n", "no", "inativo", "inativa"}:
        return False
    raise ValueError(f"valor booleano inválido: {raw_value}")


def _resolve_fk_by_id(model, raw_value, field_name):
    pk = _parse_int(raw_value, field_name)
    item = model.objects.filter(pk=pk).first()
    if not item:
        raise ValueError(f"{field_name} não encontrado: {pk}")
    return item


def _validate_required_headers(rows, required_headers):
    if not rows:
        raise ValueError("A planilha não possui linhas de dados.")
    available = set(rows[0].keys())
    missing = [header for header in required_headers if header not in available]
    if missing:
        raise ValueError(f"Cabeçalhos obrigatórios ausentes: {', '.join(missing)}")


def _render_import_page(request, form, title, subtitle, back_url, required_columns, optional_columns):
    return render(
        request,
        "cadastros/import_page.html",
        {
            "form": form,
            "title": title,
            "subtitle": subtitle,
            "back_url": back_url,
            "required_columns": required_columns,
            "optional_columns": optional_columns,
        },
    )


def _apply_import_result_messages(request, created, updated, errors):
    if created or updated:
        messages.success(
            request,
            f"Importação concluída. Criados: {created}. Atualizados: {updated}.",
        )
    if errors:
        preview = "; ".join(errors[:5])
        extra = "" if len(errors) <= 5 else f" (+{len(errors) - 5} erros)"
        messages.error(request, f"Falhas na importação: {preview}{extra}")
    elif not created and not updated:
        messages.warning(request, "Nenhum registro foi importado.")


def _import_secretarias_rows(rows):
    required_headers = ["nome", "sigla"]
    _validate_required_headers(rows, required_headers)

    created = 0
    updated = 0
    errors = []
    for index, row in enumerate(rows, start=2):
        try:
            nome = _text_value(row.get("nome"), required=True, field_name="nome")
            sigla = _text_value(row.get("sigla"), required=True, field_name="sigla")
            defaults = {
                "nome": nome,
                "responsavel": _text_value(row.get("responsavel")),
                "telefone": _text_value(row.get("telefone")),
                "email": _text_value(row.get("email")),
                "ativa": _parse_bool(row.get("ativa"), default=True),
            }
            _, was_created = Secretaria.objects.update_or_create(sigla=sigla, defaults=defaults)
            if was_created:
                created += 1
            else:
                updated += 1
        except Exception as exc:
            errors.append(f"Linha {index}: {exc}")
    return created, updated, errors


def _import_servidores_rows(rows):
    required_headers = ["nome", "matricula", "cargo", "secretaria_id"]
    _validate_required_headers(rows, required_headers)

    created = 0
    updated = 0
    errors = []
    for index, row in enumerate(rows, start=2):
        try:
            nome = _text_value(row.get("nome"), required=True, field_name="nome")
            matricula = _text_value(row.get("matricula"), required=True, field_name="matricula")
            cargo = _text_value(row.get("cargo"), required=True, field_name="cargo")
            secretaria = _resolve_fk_by_id(Secretaria, row.get("secretaria_id"), "secretaria_id")
            defaults = {
                "nome": nome,
                "cargo": cargo,
                "email": _text_value(row.get("email")),
                "telefone": _text_value(row.get("telefone")),
                "ativo": _parse_bool(row.get("ativo"), default=True),
            }
            _, was_created = Servidor.objects.update_or_create(
                matricula=matricula,
                secretaria=secretaria,
                defaults=defaults,
            )
            if was_created:
                created += 1
            else:
                updated += 1
        except Exception as exc:
            errors.append(f"Linha {index}: {exc}")
    return created, updated, errors


def _import_fornecedores_rows(rows):
    required_headers = ["razao_social", "cnpj_cpf"]
    _validate_required_headers(rows, required_headers)

    created = 0
    updated = 0
    errors = []
    for index, row in enumerate(rows, start=2):
        try:
            razao_social = _text_value(row.get("razao_social"), required=True, field_name="razao_social")
            cnpj_cpf = _text_value(row.get("cnpj_cpf"), required=True, field_name="cnpj_cpf")
            defaults = {
                "razao_social": razao_social,
                "nome_fantasia": _text_value(row.get("nome_fantasia")),
                "inscricao_estadual": _text_value(row.get("inscricao_estadual")),
                "endereco": _text_value(row.get("endereco")),
                "cidade": _text_value(row.get("cidade")),
                "uf": _text_value(row.get("uf")),
                "cep": _text_value(row.get("cep")),
                "telefone": _text_value(row.get("telefone")),
                "email": _text_value(row.get("email")),
                "banco": _text_value(row.get("banco")),
                "agencia": _text_value(row.get("agencia")),
                "conta": _text_value(row.get("conta")),
                "ativo": _parse_bool(row.get("ativo"), default=True),
            }
            _, was_created = Fornecedor.objects.update_or_create(cnpj_cpf=cnpj_cpf, defaults=defaults)
            if was_created:
                created += 1
            else:
                updated += 1
        except Exception as exc:
            errors.append(f"Linha {index}: {exc}")
    return created, updated, errors


def _import_despesas_rows(rows):
    required_headers = ["numero_despesa", "secretaria_id"]
    _validate_required_headers(rows, required_headers)

    created = 0
    updated = 0
    errors = []
    for index, row in enumerate(rows, start=2):
        try:
            numero_despesa = _parse_int(row.get("numero_despesa"), "numero_despesa")
            secretaria = _resolve_fk_by_id(Secretaria, row.get("secretaria_id"), "secretaria_id")
            defaults = {
                "valor_despesa": _parse_decimal(row.get("valor_despesa"), "valor_despesa"),
            }
            _, was_created = Despesa.objects.update_or_create(
                numero_despesa=numero_despesa,
                secretaria=secretaria,
                defaults=defaults,
            )
            if was_created:
                created += 1
            else:
                updated += 1
        except Exception as exc:
            errors.append(f"Linha {index}: {exc}")
    return created, updated, errors


def _import_empenhos_rows(rows):
    aliases = {
        "numero_empenho": ["numero_empenho"],
        "numero_despesa": ["numero_despesa"],
        "valor_empenho": ["valor_empenho"],
        "dotacao": ["dotacao"],
        "elemento_despesa": ["elemento_despesa"],
        "fonte_recurso": ["fonte_recurso"],
        "secretaria": ["secretaria_id"],
        "fornecedor": ["fornecedor_id"],
        "status": ["status"],
    }
    required = [
        "numero_empenho",
        "valor_empenho",
        "elemento_despesa",
        "fonte_recurso",
        "secretaria",
        "fornecedor",
    ]

    created = 0
    updated = 0
    errors = []

    for index, row in enumerate(rows, start=2):
        try:
            payload = {key: _extract_value(row, options) for key, options in aliases.items()}
            missing = [field for field in required if payload.get(field) in (None, "")]
            if missing:
                raise ValueError(f"campos obrigatórios ausentes: {', '.join(missing)}")

            secretaria = _resolve_secretaria(payload["secretaria"])
            fornecedor = _resolve_fornecedor(payload["fornecedor"])
            numero_empenho = _parse_int(payload["numero_empenho"], "numero_empenho")
            numero_despesa = (
                _parse_int(payload["numero_despesa"], "numero_despesa")
                if payload.get("numero_despesa") not in (None, "")
                else None
            )

            defaults = {
                "numero_despesa": numero_despesa,
                "valor_empenho": _parse_decimal(payload["valor_empenho"], "valor_empenho", required=True),
                "dotacao": _parse_decimal(payload["dotacao"], "dotacao"),
                "elemento_despesa": _parse_int(payload["elemento_despesa"], "elemento_despesa"),
                "fonte_recurso": _parse_int(payload["fonte_recurso"], "fonte_recurso"),
                "fornecedor": fornecedor,
                "status": _parse_status(payload["status"]),
            }
            _, was_created = Empenho.objects.update_or_create(
                numero_empenho=numero_empenho,
                secretaria=secretaria,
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
@require_roles("ADMIN", "SECON")
def secretarias_list(request):
    q = request.GET.get("q", "").strip()
    qs = Secretaria.objects.all().order_by("nome")
    if q:
        qs = qs.filter(Q(nome__icontains=q) | Q(sigla__icontains=q))
    return render(request, "cadastros/secretarias_list.html", {"secretarias": qs, "q": q})


@login_required
@require_roles("ADMIN", "SECON")
def secretarias_create(request):
    if request.method == "POST":
        form = SecretariaForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/secretarias/")
            return redirect("secretarias_list")
    else:
        form = SecretariaForm()
    return _render_form(request, form, "Nova Secretaria")


@login_required
@require_roles("ADMIN", "SECON")
def secretarias_edit(request, pk):
    item = get_object_or_404(Secretaria, pk=pk)
    if request.method == "POST":
        form = SecretariaForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/secretarias/")
            return redirect("secretarias_list")
    else:
        form = SecretariaForm(instance=item)
    return _render_form(request, form, "Editar Secretaria")


@login_required
@require_roles("ADMIN", "SECON")
def secretarias_import(request):
    if request.method == "POST":
        form = SpreadsheetImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                rows = _read_spreadsheet(form.cleaned_data["arquivo"], form.cleaned_data["aba"].strip())
                created, updated, errors = _import_secretarias_rows(rows)
                _apply_import_result_messages(request, created, updated, errors)
                return redirect("secretarias_list")
            except Exception as exc:
                messages.error(request, f"Não foi possível importar a planilha: {exc}")
    else:
        form = SpreadsheetImportForm()
    return _render_import_page(
        request,
        form,
        "Importar Secretarias",
        "Envie planilha no layout padronizado para criar/atualizar registros",
        "/cadastros/secretarias/",
        ["nome", "sigla"],
        ["responsavel", "telefone", "email", "ativa"],
    )


@login_required
@require_roles("ADMIN", "SECON")
def servidores_list(request):
    q = request.GET.get("q", "").strip()
    qs = Servidor.objects.select_related("secretaria").all().order_by("nome")
    if q:
        qs = qs.filter(Q(nome__icontains=q) | Q(matricula__icontains=q))
    return render(request, "cadastros/servidores_list.html", {"servidores": qs, "q": q})


@login_required
@require_roles("ADMIN", "SECON")
def servidores_create(request):
    if request.method == "POST":
        form = ServidorForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/servidores/")
            return redirect("servidores_list")
    else:
        form = ServidorForm()
    return _render_form(request, form, "Novo Servidor")


@login_required
@require_roles("ADMIN", "SECON")
def servidores_edit(request, pk):
    item = get_object_or_404(Servidor, pk=pk)
    if request.method == "POST":
        form = ServidorForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/servidores/")
            return redirect("servidores_list")
    else:
        form = ServidorForm(instance=item)
    return _render_form(request, form, "Editar Servidor")


@login_required
@require_roles("ADMIN", "SECON")
def servidores_import(request):
    if request.method == "POST":
        form = SpreadsheetImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                rows = _read_spreadsheet(form.cleaned_data["arquivo"], form.cleaned_data["aba"].strip())
                created, updated, errors = _import_servidores_rows(rows)
                _apply_import_result_messages(request, created, updated, errors)
                return redirect("servidores_list")
            except Exception as exc:
                messages.error(request, f"Não foi possível importar a planilha: {exc}")
    else:
        form = SpreadsheetImportForm()
    return _render_import_page(
        request,
        form,
        "Importar Servidores",
        "Envie planilha no layout padronizado para criar/atualizar registros",
        "/cadastros/servidores/",
        ["nome", "matricula", "cargo", "secretaria_id"],
        ["email", "telefone", "ativo"],
    )


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def fornecedores_buscar(request):
    q = request.GET.get("q", "").strip()
    if len(q) < 2:
        return JsonResponse([], safe=False)
    qs = Fornecedor.objects.filter(
        Q(cnpj_cpf__icontains=q) | Q(razao_social__icontains=q)
    ).filter(ativo=True).order_by("razao_social")[:15]
    results = [
        {
            "id": f.id,
            "cnpj_cpf": f.cnpj_cpf,
            "razao_social": f.razao_social,
            "nome_fantasia": f.nome_fantasia,
        }
        for f in qs
    ]
    return JsonResponse(results, safe=False)


@login_required
@require_roles("ADMIN", "SECON")
def fornecedores_list(request):
    q = request.GET.get("q", "").strip()
    qs = Fornecedor.objects.all().order_by("razao_social")
    if q:
        qs = qs.filter(Q(razao_social__icontains=q) | Q(cnpj_cpf__icontains=q))
    return render(request, "cadastros/fornecedores_list.html", {"fornecedores": qs, "q": q})


@login_required
@require_roles("ADMIN", "SECON")
def fornecedores_create(request):
    if request.method == "POST":
        form = FornecedorForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/fornecedores/")
            return redirect("fornecedores_list")
    else:
        form = FornecedorForm()
    return _render_form(request, form, "Novo Fornecedor")


@login_required
@require_roles("ADMIN", "SECON")
def fornecedores_edit(request, pk):
    item = get_object_or_404(Fornecedor, pk=pk)
    if request.method == "POST":
        form = FornecedorForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/fornecedores/")
            return redirect("fornecedores_list")
    else:
        form = FornecedorForm(instance=item)
    return _render_form(request, form, "Editar Fornecedor")


@login_required
@require_roles("ADMIN", "SECON")
def fornecedores_import(request):
    if request.method == "POST":
        form = SpreadsheetImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                rows = _read_spreadsheet(form.cleaned_data["arquivo"], form.cleaned_data["aba"].strip())
                created, updated, errors = _import_fornecedores_rows(rows)
                _apply_import_result_messages(request, created, updated, errors)
                return redirect("fornecedores_list")
            except Exception as exc:
                messages.error(request, f"Não foi possível importar a planilha: {exc}")
    else:
        form = SpreadsheetImportForm()
    return _render_import_page(
        request,
        form,
        "Importar Fornecedores",
        "Envie planilha no layout padronizado para criar/atualizar registros",
        "/cadastros/fornecedores/",
        ["razao_social", "cnpj_cpf"],
        [
            "nome_fantasia",
            "inscricao_estadual",
            "endereco",
            "cidade",
            "uf",
            "cep",
            "telefone",
            "email",
            "banco",
            "agencia",
            "conta",
            "ativo",
        ],
    )


@login_required
@require_roles("ADMIN", "SECON")
def empenhos_list(request):
    q = request.GET.get("q", "").strip()
    qs = Empenho.objects.select_related("secretaria", "fornecedor").all().order_by("-created_at")
    if q:
        qs = qs.filter(Q(numero_empenho__icontains=q) | Q(fornecedor__razao_social__icontains=q))
    return render(request, "cadastros/empenhos_list.html", {"empenhos": qs, "q": q})


@login_required
@require_roles("ADMIN", "SECON")
def empenhos_create(request):
    if request.method == "POST":
        form = EmpenhoForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/empenhos/")
            return redirect("empenhos_list")
    else:
        form = EmpenhoForm()
    return _render_form(request, form, "Novo Empenho")


@login_required
@require_roles("ADMIN", "SECON")
def empenhos_edit(request, pk):
    item = get_object_or_404(Empenho, pk=pk)
    if request.method == "POST":
        form = EmpenhoForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/empenhos/")
            return redirect("empenhos_list")
    else:
        form = EmpenhoForm(instance=item)
    return _render_form(request, form, "Editar Empenho")


@login_required
@require_roles("ADMIN", "SECON")
def empenhos_import(request):
    if request.method == "POST":
        form = EmpenhoImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                rows = _read_spreadsheet(form.cleaned_data["arquivo"], form.cleaned_data["aba"].strip())
                created, updated, errors = _import_empenhos_rows(rows)
                _apply_import_result_messages(request, created, updated, errors)
                return redirect("empenhos_list")
            except Exception as exc:
                messages.error(request, f"Não foi possível importar a planilha: {exc}")
    else:
        form = EmpenhoImportForm()
    return _render_import_page(
        request,
        form,
        "Importar Empenhos",
        "Envie planilha no layout padronizado para criar/atualizar registros",
        "/cadastros/empenhos/",
        [
            "numero_empenho",
            "valor_empenho",
            "elemento_despesa",
            "fonte_recurso",
            "secretaria_id",
            "fornecedor_id",
        ],
        ["numero_despesa", "dotacao", "status"],
    )


@login_required
@require_roles("ADMIN", "SECON")
def despesas_list(request):
    q = request.GET.get("q", "").strip()
    qs = Despesa.objects.select_related("secretaria").all().order_by("-created_at")
    if q:
        qs = qs.filter(Q(numero_despesa__icontains=q) | Q(secretaria__sigla__icontains=q))
    return render(request, "cadastros/despesas_list.html", {"despesas": qs, "q": q})


@login_required
@require_roles("ADMIN", "SECON")
def despesas_create(request):
    if request.method == "POST":
        form = DespesaForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/despesas/")
            return redirect("despesas_list")
    else:
        form = DespesaForm()
    return _render_form(request, form, "Nova Despesa")


@login_required
@require_roles("ADMIN", "SECON")
def despesas_edit(request, pk):
    item = get_object_or_404(Despesa, pk=pk)
    if request.method == "POST":
        form = DespesaForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/despesas/")
            return redirect("despesas_list")
    else:
        form = DespesaForm(instance=item)
    return _render_form(request, form, "Editar Despesa")


@login_required
@require_roles("ADMIN", "SECON")
def despesas_import(request):
    if request.method == "POST":
        form = SpreadsheetImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                rows = _read_spreadsheet(form.cleaned_data["arquivo"], form.cleaned_data["aba"].strip())
                created, updated, errors = _import_despesas_rows(rows)
                _apply_import_result_messages(request, created, updated, errors)
                return redirect("despesas_list")
            except Exception as exc:
                messages.error(request, f"Não foi possível importar a planilha: {exc}")
    else:
        form = SpreadsheetImportForm()
    return _render_import_page(
        request,
        form,
        "Importar Despesas",
        "Envie planilha no layout padronizado para criar/atualizar registros",
        "/cadastros/despesas/",
        ["numero_despesa", "secretaria_id"],
        ["valor_despesa"],
    )


@login_required
@require_roles("ADMIN", "SECON")
def versoes_list(request):
    qs = Versao.objects.all().order_by("-data_lancamento")
    return render(request, "cadastros/versoes_list.html", {"versoes": qs})


@login_required
@require_roles("ADMIN", "SECON")
def versoes_create(request):
    if request.method == "POST":
        form = VersaoForm(request.POST)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/versoes/")
            return redirect("versoes_list")
    else:
        form = VersaoForm()
    return _render_form(request, form, "Nova Versão")


@login_required
@require_roles("ADMIN", "SECON")
def versoes_edit(request, pk):
    item = get_object_or_404(Versao, pk=pk)
    if request.method == "POST":
        form = VersaoForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            if is_htmx(request):
                return htmx_redirect("/cadastros/versoes/")
            return redirect("versoes_list")
    else:
        form = VersaoForm(instance=item)
    return _render_form(request, form, "Editar Versão")
