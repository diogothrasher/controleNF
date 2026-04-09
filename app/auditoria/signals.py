from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.db import connection
from .models import HistoricoAlteracao
from .threadlocal import get_current_user

AUDITED_MODELS = [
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


def _model_label(instance):
    return f"{instance._meta.app_label}.{instance.__class__.__name__}"


@receiver(pre_save)
def capture_pre_save(sender, instance, **kwargs):
    if _model_label(instance) not in AUDITED_MODELS:
        return
    if not instance.pk:
        return
    if connection.vendor == "postgresql":
        return
    try:
        instance._pre_save_snapshot = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        instance._pre_save_snapshot = None


@receiver(post_save)
def log_changes(sender, instance, created, **kwargs):
    if _model_label(instance) not in AUDITED_MODELS:
        return
    if created:
        return
    if connection.vendor == "postgresql":
        return
    before = getattr(instance, "_pre_save_snapshot", None)
    if not before:
        return
    user = get_current_user()
    if not user:
        return
    for field in instance._meta.fields:
        if field.name in ("id", "created_at", "updated_at"):
            continue
        old_val = getattr(before, field.name)
        new_val = getattr(instance, field.name)
        if old_val != new_val:
            HistoricoAlteracao.objects.create(
                tabela_afetada=instance._meta.db_table,
                campo_afetado=field.name,
                id_registro=instance.pk,
                valor_anterior=str(old_val) if old_val is not None else None,
                valor_novo=str(new_val) if new_val is not None else None,
                usuario=user,
            )
