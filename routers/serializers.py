from rest_framework import serializers

from .models import MikrotikRouter, RouterInterface


class RouterInterfaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouterInterface
        fields = [
            'id', 'name', 'interface_type', 'mac_address',
            'is_running', 'is_disabled', 'rx_bytes', 'tx_bytes',
            'rx_rate', 'tx_rate', 'last_updated',
        ]


class MikrotikRouterSerializer(serializers.ModelSerializer):
    interfaces = RouterInterfaceSerializer(many=True, read_only=True)
    owner_name = serializers.CharField(source='owner.username', read_only=True)

    class Meta:
        model = MikrotikRouter
        fields = [
            'id', 'name', 'host', 'port', 'username', 'use_ssl',
            'is_active', 'status', 'last_seen', 'uptime',
            'description', 'owner', 'owner_name', 'interfaces',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['status', 'last_seen', 'uptime', 'owner']
        extra_kwargs = {'password': {'write_only': True}}


class MikrotikRouterListSerializer(serializers.ModelSerializer):
    interface_count = serializers.IntegerField(source='interfaces.count', read_only=True)

    class Meta:
        model = MikrotikRouter
        fields = [
            'id', 'name', 'host', 'status', 'is_active',
            'last_seen', 'uptime', 'interface_count',
        ]
