from io import BytesIO
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render
from core.permissions import require_roles
from documentos.models import NotaFiscal, Ticket, Movimentacao
from cadastros.models import Fornecedor, Secretaria, Empenho
from reportlab.pdfgen import canvas


def _pdf_response(title, rows, columns):
    buffer = BytesIO()
    p = canvas.Canvas(buffer)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, 800, title)
    p.setFont("Helvetica", 10)
    y = 770
    p.drawString(40, y, " | ".join(columns))
    y -= 15
    for row in rows[:200]:
        p.drawString(40, y, " | ".join(row))
        y -= 12
        if y < 40:
            p.showPage()
            y = 800
    p.showPage()
    p.save()
    pdf = buffer.getvalue()
    buffer.close()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=relatorio.pdf"
    return response


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def relatorio_notas(request):
    qs = NotaFiscal.objects.select_related("fornecedor", "secretaria_atual", "empenho").all()
    data_emissao_ini = request.GET.get("data_emissao_ini")
    data_emissao_fim = request.GET.get("data_emissao_fim")
    data_receb_ini = request.GET.get("data_receb_ini")
    data_receb_fim = request.GET.get("data_receb_fim")
    fornecedor = request.GET.get("fornecedor")
    secretaria = request.GET.get("secretaria")
    status = request.GET.get("status")
    empenho = request.GET.get("empenho")

    if data_emissao_ini:
        qs = qs.filter(data_emissao__gte=data_emissao_ini)
    if data_emissao_fim:
        qs = qs.filter(data_emissao__lte=data_emissao_fim)
    if data_receb_ini:
        qs = qs.filter(data_recebimento__gte=data_receb_ini)
    if data_receb_fim:
        qs = qs.filter(data_recebimento__lte=data_receb_fim)
    if fornecedor:
        qs = qs.filter(fornecedor_id=fornecedor)
    if secretaria:
        qs = qs.filter(secretaria_atual_id=secretaria)
    active_status_values = {value for value, _ in NotaFiscal.STATUS_CHOICES_ACTIVE}
    if status in active_status_values:
        qs = qs.filter(status=status)
    if empenho:
        qs = qs.filter(empenho_id=empenho)

    total = qs.count()
    valor_total = qs.aggregate(total=Sum("valor")).get("total") or 0

    export = request.GET.get("export")
    if export == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = "attachment; filename=relatorio_notas.csv"
        response.write("numero,serie,tipo,fornecedor,secretaria,valor,status\n")
        for nf in qs:
            response.write(
                f"{nf.numero},{nf.serie},{nf.get_tipo_display()},{nf.fornecedor.razao_social},{nf.secretaria_atual.sigla},{nf.valor},{nf.get_status_display()}\n"
            )
        return response
    if export == "pdf":
        rows = [
            [nf.numero, nf.serie, nf.get_tipo_display(), nf.fornecedor.razao_social, str(nf.valor)]
            for nf in qs
        ]
        return _pdf_response("Relatório de Notas Fiscais", rows, ["Número", "Série", "Tipo", "Fornecedor", "Valor"])

    return render(
        request,
        "relatorios/relatorio_notas.html",
        {
            "notas": qs,
            "total": total,
            "valor_total": valor_total,
            "fornecedores": Fornecedor.objects.all(),
            "secretarias": Secretaria.objects.all(),
            "empenhos": Empenho.objects.all(),
            "status_choices": NotaFiscal.STATUS_CHOICES_ACTIVE,
        },
    )


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def relatorio_tickets(request):
    qs = Ticket.objects.select_related("secretaria").all()
    data_ini = request.GET.get("data_ini")
    data_fim = request.GET.get("data_fim")
    placa = request.GET.get("placa")
    secretaria = request.GET.get("secretaria")
    if data_ini:
        qs = qs.filter(data__gte=data_ini)
    if data_fim:
        qs = qs.filter(data__lte=data_fim)
    if placa:
        qs = qs.filter(placa_veiculo__icontains=placa)
    if secretaria:
        qs = qs.filter(secretaria_id=secretaria)

    export = request.GET.get("export")
    if export == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = "attachment; filename=relatorio_tickets.csv"
        response.write("placa,data,horario,peso,secretaria\n")
        for t in qs:
            response.write(f"{t.placa_veiculo},{t.data},{t.horario},{t.peso_kg},{t.secretaria.sigla}\n")
        return response
    if export == "pdf":
        rows = [[t.placa_veiculo, str(t.data), str(t.horario), str(t.peso_kg)] for t in qs]
        return _pdf_response("Relatório de Tickets", rows, ["Placa", "Data", "Hora", "Peso"])

    return render(
        request,
        "relatorios/relatorio_tickets.html",
        {"tickets": qs, "secretarias": Secretaria.objects.all()},
    )


@login_required
@require_roles("ADMIN", "USUARIO", "SECON")
def relatorio_movimentacoes(request):
    qs = Movimentacao.objects.select_related("nota_fiscal", "ticket").all()
    data_ini = request.GET.get("data_ini")
    data_fim = request.GET.get("data_fim")
    if data_ini:
        qs = qs.filter(data_movimentacao__date__gte=data_ini)
    if data_fim:
        qs = qs.filter(data_movimentacao__date__lte=data_fim)

    export = request.GET.get("export")
    if export == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = "attachment; filename=relatorio_movimentacoes.csv"
        response.write("tipo,documento,data,status_anterior,status_novo\n")
        for m in qs:
            response.write(f"{m.tipo_documento},{m.documento_id},{m.data_movimentacao},{m.status_anterior},{m.status_novo}\n")
        return response
    if export == "pdf":
        rows = [[m.tipo_documento, str(m.documento_id), str(m.data_movimentacao)] for m in qs]
        return _pdf_response("Relatório de Movimentações", rows, ["Tipo", "Documento", "Data"])

    return render(request, "relatorios/relatorio_movimentacoes.html", {"movimentacoes": qs})
