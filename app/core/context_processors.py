from django.db.utils import OperationalError


def sidebar_counts(request):
    data = {
        "count_nfs": 0,
        "count_tickets": 0,
        "count_movs": 0,
        "count_controle": 0,
    }
    try:
        from documentos.models import NotaFiscal, Ticket, Movimentacao
        from controle.models import ControleInterno
        data.update(
            {
                "count_nfs": NotaFiscal.objects.count(),
                "count_tickets": Ticket.objects.count(),
                "count_movs": Movimentacao.objects.count(),
                "count_controle": ControleInterno.objects.count(),
            }
        )
    except (OperationalError, Exception):
        pass
    return data
