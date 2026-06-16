from rest_framework import serializers

from .models import InterfaceMetric, MetricSnapshot


class InterfaceMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterfaceMetric
        fields = [
            'interface_name', 'rx_rate', 'tx_rate',
            'rx_bytes', 'tx_bytes', 'is_running',
        ]


class MetricSnapshotSerializer(serializers.ModelSerializer):
    interface_metrics = InterfaceMetricSerializer(many=True, read_only=True)
    memory_usage_percent = serializers.FloatField(read_only=True)
    router_name = serializers.CharField(source='router.name', read_only=True)

    class Meta:
        model = MetricSnapshot
        fields = [
            'id', 'router', 'router_name', 'timestamp', 'cpu_load',
            'free_memory', 'total_memory', 'memory_usage_percent',
            'latency_ms', 'total_rx_rate', 'total_tx_rate',
            'uptime', 'interface_metrics',
        ]


class DashboardSummarySerializer(serializers.Serializer):
    total_routers = serializers.IntegerField()
    online_routers = serializers.IntegerField()
    offline_routers = serializers.IntegerField()
    avg_latency = serializers.FloatField(allow_null=True)
    avg_cpu = serializers.FloatField(allow_null=True)
    total_bandwidth_rx = serializers.IntegerField()
    total_bandwidth_tx = serializers.IntegerField()
