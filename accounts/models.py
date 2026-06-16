from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Administrador'),
        ('operator', 'Operador'),
        ('viewer', 'Visualizador'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='viewer',
        verbose_name='Perfil',
    )
    company = models.CharField(max_length=200, blank=True, verbose_name='Empresa')

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'

    def __str__(self):
        return self.username

    @property
    def is_admin_role(self):
        return self.role == 'admin' or self.is_superuser

    @property
    def can_manage_routers(self):
        return self.role in ('admin', 'operator') or self.is_superuser
