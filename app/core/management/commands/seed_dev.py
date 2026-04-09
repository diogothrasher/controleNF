from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from cadastros.models import Secretaria


class Command(BaseCommand):
    help = "Cria dados de exemplo e um admin padrão (DEV)"

    def handle(self, *args, **options):
        secretarias = [
            ("Secretaria de Administração", "SEMAD"),
            ("Secretaria de Finanças", "SEFIN"),
            ("Secretaria de Educação", "SEMED"),
            ("Secretaria de Saúde", "SEMSA"),
            ("Secretaria de Obras", "SEMOB"),
        ]
        for nome, sigla in secretarias:
            Secretaria.objects.get_or_create(nome=nome, sigla=sigla)

        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin",
                email="admin@varginha.mg.gov.br",
                password="admin123",
                role="ADMIN",
            )
            self.stdout.write(self.style.SUCCESS("Usuário admin criado: admin/admin123"))
        else:
            self.stdout.write("Usuário admin já existe")
