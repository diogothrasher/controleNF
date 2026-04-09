import json
from datetime import datetime
from django.core.management.base import BaseCommand
from django.apps import apps


class Command(BaseCommand):
    help = "Gera backup JSON das entidades principais"

    def add_arguments(self, parser):
        parser.add_argument("--output", default=None, help="Caminho do arquivo de saída")

    def handle(self, *args, **options):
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

        output = options["output"]
        if not output:
            ts = datetime.now().strftime("%Y-%m-%d_%H-%M")
            output = f"backup_controle_nf_{ts}.json"
        with open(output, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        self.stdout.write(self.style.SUCCESS(f"Backup gerado em {output}"))
