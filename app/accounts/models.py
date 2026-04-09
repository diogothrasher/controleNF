from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_ADMIN = "ADMIN"
    ROLE_USUARIO = "USUARIO"
    ROLE_SECON = "SECON"

    ROLE_CHOICES = [
        (ROLE_ADMIN, "Administrador"),
        (ROLE_USUARIO, "Usuário"),
        (ROLE_SECON, "SECON"),
    ]

    matricula = models.CharField(max_length=50, blank=True)
    secretaria = models.ForeignKey(
        "cadastros.Secretaria",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="usuarios",
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_USUARIO)

    def __str__(self) -> str:
        return self.get_full_name() or self.username
