from django.contrib import admin

from .models import InterfaceMetric, MetricSnapshot


class InterfaceMetricInline(admin.TabularInline):
    model = InterfaceMetric
    extra = 0
    readonly_fields = ('interface_name', 'rx_rate', 'tx_rate', 'is_running')


@admin.register(MetricSnapshot)
class MetricSnapshotAdmin(admin.ModelAdmin):
    list_display = ('router', 'timestamp', 'cpu_load', 'latency_ms', 'total_rx_rate', 'total_tx_rate')
    list_filter = ('router', 'timestamp')
    date_hierarchy = 'timestamp'
    inlines = [InterfaceMetricInline]


@admin.register(InterfaceMetric)
class InterfaceMetricAdmin(admin.ModelAdmin):
    list_display = ('interface_name', 'snapshot', 'rx_rate', 'tx_rate', 'is_running')
