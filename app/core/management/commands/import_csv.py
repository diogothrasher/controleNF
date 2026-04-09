import csv
from django.core.management.base import BaseCommand, CommandError
from django.apps import apps


class Command(BaseCommand):
    help = "Importa CSV para modelos suportados"

    def add_arguments(self, parser):
        parser.add_argument("--model", required=True, help="ex: cadastros.Fornecedor")
        parser.add_argument("--file", required=True, help="Caminho do CSV")

    def handle(self, *args, **options):
        model_label = options["model"]
        path = options["file"]
        try:
            model = apps.get_model(model_label)
        except LookupError as exc:
            raise CommandError(f"Modelo inválido: {model_label}") from exc

        with open(path, newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            created = 0
            for row in reader:
                model.objects.create(**row)
                created += 1

        self.stdout.write(self.style.SUCCESS(f"Importados {created} registros para {model_label}"))
