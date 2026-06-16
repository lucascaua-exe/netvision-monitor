from django.db import models
from django.conf import settings


class MikrotikRouter(models.Model):
    STATUS_CHOICES = [
        ('online', 'Online'),
        ('offline', 'Offline'),
        ('unknown', 'Desconhecido'),
    ]

    name = models.CharField(max_length=100, verbose_name='Nome')
    host = models.GenericIPAddressField(verbose_name='Endereço IP')
    port = models.PositiveIntegerField(default=8728, verbose_name='Porta API')
    username = models.CharField(max_length=100, verbose_name='Usuário')
    password = models.CharField(max_length=255, verbose_name='Senha')
    use_ssl = models.BooleanField(default=False, verbose_name='Usar SSL')
    is_active = models.BooleanField(default=True, verbose_name='Ativo')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='unknown',
        verbose_name='Status',
    )
    last_seen = models.DateTimeField(null=True, blank=True, verbose_name='Última conexão')
    uptime = models.CharField(max_length=100, blank=True, verbose_name='Uptime')
    description = models.TextField(blank=True, verbose_name='Descrição')
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='routers',
        verbose_name='Proprietário',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Roteador Mikrotik'
        verbose_name_plural = 'Roteadores Mikrotik'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.host})'


class RouterInterface(models.Model):
    router = models.ForeignKey(
        MikrotikRouter,
        on_delete=models.CASCADE,
        related_name='interfaces',
        verbose_name='Roteador',
    )
    name = models.CharField(max_length=100, verbose_name='Nome')
    interface_type = models.CharField(max_length=50, blank=True, verbose_name='Tipo')
    mac_address = models.CharField(max_length=17, blank=True, verbose_name='MAC')
    is_running = models.BooleanField(default=False, verbose_name='Ativa')
    is_disabled = models.BooleanField(default=False, verbose_name='Desabilitada')
    rx_bytes = models.BigIntegerField(default=0, verbose_name='Bytes recebidos')
    tx_bytes = models.BigIntegerField(default=0, verbose_name='Bytes enviados')
    rx_rate = models.BigIntegerField(default=0, verbose_name='Taxa RX (bps)')
    tx_rate = models.BigIntegerField(default=0, verbose_name='Taxa TX (bps)')
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Interface'
        verbose_name_plural = 'Interfaces'
        unique_together = ['router', 'name']
        ordering = ['name']

    def __str__(self):
        return f'{self.router.name} - {self.name}'
