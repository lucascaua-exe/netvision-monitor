from django.db import models
from django.conf import settings


class Report(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pendente'),
        ('generating', 'Gerando'),
        ('ready', 'Pronto'),
        ('failed', 'Falhou'),
    ]

    TYPE_CHOICES = [
        ('daily', 'Diário'),
        ('weekly', 'Semanal'),
        ('monthly', 'Mensal'),
        ('custom', 'Personalizado'),
    ]

    title = models.CharField(max_length=200, verbose_name='Título')
    report_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='daily')
    router = models.ForeignKey(
        'routers.MikrotikRouter',
        on_delete=models.CASCADE,
        related_name='reports',
        null=True,
        blank=True,
        verbose_name='Roteador',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reports',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    file = models.FileField(upload_to='reports/', blank=True, null=True)
    date_from = models.DateTimeField(verbose_name='Data inicial')
    date_to = models.DateTimeField(verbose_name='Data final')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Relatório'
        verbose_name_plural = 'Relatórios'
        ordering = ['-created_at']

    def __str__(self):
        return self.title
