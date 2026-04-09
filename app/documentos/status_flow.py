from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .models import NotaFiscal, NotaFiscalStatusHistorico


def _create_status_history(
    nota,
    status_anterior,
    status_novo,
    changed_by=None,
    origem=NotaFiscalStatusHistorico.ORIGEM_MANUAL,
    changed_at=None,
):
    NotaFiscalStatusHistorico.objects.create(
        nota_fiscal=nota,
        status_anterior=status_anterior or "",
        status_novo=status_novo,
        data_mudanca=changed_at or timezone.now(),
        alterado_por=changed_by,
        origem=origem,
    )


def ensure_initial_history_for_note(nota, changed_by=None):
    if nota.historico_status.exists():
        return False
    _create_status_history(
        nota,
        status_anterior="",
        status_novo=nota.status,
        changed_by=changed_by,
        origem=NotaFiscalStatusHistorico.ORIGEM_MANUAL,
        changed_at=nota.created_at,
    )
    return True


def ensure_initial_history_for_all_notes():
    missing = NotaFiscal.objects.filter(historico_status__isnull=True).only("id", "status", "created_at")
    created = 0
    for nota in missing.iterator():
        ensure_initial_history_for_note(nota)
        created += 1
    return created


def update_note_status(nota, new_status, changed_by=None, origem=NotaFiscalStatusHistorico.ORIGEM_MANUAL):
    if new_status == nota.status:
        return False

    old_status = nota.status
    nota.status = new_status
    nota.save(update_fields=["status", "updated_at"])
    _create_status_history(
        nota,
        status_anterior=old_status,
        status_novo=new_status,
        changed_by=changed_by,
        origem=origem,
    )
    return True


def apply_automatic_status_transition():
    """Automatically move notas from 'recebida' to 'em_analise' after 1 minute."""
    threshold = timezone.now() - timedelta(minutes=1)
    qs = NotaFiscal.objects.filter(
        status=NotaFiscal.STATUS_RECEBIDA,
        created_at__lte=threshold,
    ).only("id", "status", "updated_at")

    transitioned = 0
    with transaction.atomic():
        for nota in qs.select_for_update().iterator():
            changed = update_note_status(
                nota,
                NotaFiscal.STATUS_EM_ANALISE,
                changed_by=None,
                origem=NotaFiscalStatusHistorico.ORIGEM_AUTOMATICA,
            )
            if changed:
                transitioned += 1
    return transitioned


def run_status_automation():
    ensure_initial_history_for_all_notes()
    return apply_automatic_status_transition()
