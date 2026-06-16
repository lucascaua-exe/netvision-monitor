from django.db import models


class MetricSnapshot(models.Model):
    router = models.ForeignKey(
        'routers.MikrotikRouter',
        on_delete=models.CASCADE,
        related_name='snapshots',
        verbose_name='Roteador',
    )
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    cpu_load = models.FloatField(default=0, verbose_name='CPU (%)')
    free_memory = models.BigIntegerField(default=0, verbose_name='Memória livre')
    total_memory = models.BigIntegerField(default=0, verbose_name='Memória total')
    latency_ms = models.FloatField(null=True, blank=True, verbose_name='Latência (ms)')
    total_rx_rate = models.BigIntegerField(default=0, verbose_name='Taxa RX total (bps)')
    total_tx_rate = models.BigIntegerField(default=0, verbose_name='Taxa TX total (bps)')
    uptime = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = 'Snapshot de Métricas'
        verbose_name_plural = 'Snapshots de Métricas'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['router', '-timestamp']),
        ]

    def __str__(self):
        return f'{self.router.name} @ {self.timestamp}'

    @property
    def memory_usage_percent(self):
        if self.total_memory > 0:
            used = self.total_memory - self.free_memory
            return round((used / self.total_memory) * 100, 1)
        return 0


class InterfaceMetric(models.Model):
    snapshot = models.ForeignKey(
        MetricSnapshot,
        on_delete=models.CASCADE,
        related_name='interface_metrics',
        verbose_name='Snapshot',
    )
    interface_name = models.CharField(max_length=100, verbose_name='Interface')
    rx_rate = models.BigIntegerField(default=0, verbose_name='Taxa RX (bps)')
    tx_rate = models.BigIntegerField(default=0, verbose_name='Taxa TX (bps)')
    rx_bytes = models.BigIntegerField(default=0)
    tx_bytes = models.BigIntegerField(default=0)
    is_running = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Métrica de Interface'
        verbose_name_plural = 'Métricas de Interface'

    def __str__(self):
        return f'{self.interface_name} - {self.snapshot.timestamp}'
