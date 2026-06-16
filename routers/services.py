import logging
import socket
import time
from typing import Any

from django.utils import timezone

logger = logging.getLogger(__name__)


class MikrotikService:
    """Serviço de integração com a API RouterOS via librouteros."""

    def __init__(self, host: str, username: str, password: str, port: int = 8728, use_ssl: bool = False):
        self.host = host
        self.username = username
        self.password = password
        self.port = port
        self.use_ssl = use_ssl

    def _connect(self):
        try:
            import librouteros
        except ImportError as exc:
            raise ImportError('librouteros não instalado') from exc

        return librouteros.connect(
            host=self.host,
            username=self.username,
            password=self.password,
            port=self.port,
            ssl=self.use_ssl,
        )

    def test_connection(self) -> dict[str, Any]:
        try:
            api = self._connect()
            identity = list(api('/system/identity/print'))
            api.close()
            return {
                'success': True,
                'identity': identity[0].get('name', 'Unknown') if identity else 'Unknown',
            }
        except Exception as exc:
            logger.warning('Falha ao conectar em %s: %s', self.host, exc)
            return {'success': False, 'error': str(exc)}

    def collect_metrics(self) -> dict[str, Any]:
        try:
            api = self._connect()
            resources = list(api('/system/resource/print'))
            interfaces = list(api('/interface/print'))
            api.close()

            resource = resources[0] if resources else {}
            uptime = resource.get('uptime', '')

            parsed_interfaces = []
            for iface in interfaces:
                parsed_interfaces.append({
                    'name': iface.get('name', ''),
                    'type': iface.get('type', ''),
                    'mac_address': iface.get('mac-address', ''),
                    'running': iface.get('running', 'false') == 'true',
                    'disabled': iface.get('disabled', 'false') == 'true',
                    'rx_bytes': int(iface.get('rx-byte', 0) or 0),
                    'tx_bytes': int(iface.get('tx-byte', 0) or 0),
                    'rx_rate': int(iface.get('rx-rate', 0) or 0),
                    'tx_rate': int(iface.get('tx-rate', 0) or 0),
                })

            return {
                'success': True,
                'uptime': uptime,
                'cpu_load': float(resource.get('cpu-load', 0) or 0),
                'free_memory': int(resource.get('free-memory', 0) or 0),
                'total_memory': int(resource.get('total-memory', 0) or 0),
                'interfaces': parsed_interfaces,
            }
        except Exception as exc:
            logger.error('Erro ao coletar métricas de %s: %s', self.host, exc)
            return {'success': False, 'error': str(exc)}

    def measure_latency(self, target: str | None = None, count: int = 3) -> float | None:
        target = target or self.host
        try:
            api = self._connect()
            results = list(api('/ping', **{'address': target, 'count': str(count)}))
            api.close()

            times = []
            for result in results:
                if 'time' in result:
                    time_str = result['time']
                    if isinstance(time_str, str) and 'ms' in time_str:
                        times.append(float(time_str.replace('ms', '').strip()))
                    elif isinstance(time_str, (int, float)):
                        times.append(float(time_str))

            return sum(times) / len(times) if times else None
        except Exception:
            return self._fallback_ping_latency(target)

    def _fallback_ping_latency(self, target: str) -> float | None:
        try:
            start = time.time()
            sock = socket.create_connection((target, self.port), timeout=5)
            sock.close()
            return (time.time() - start) * 1000
        except OSError:
            return None

    @staticmethod
    def update_router_from_metrics(router, metrics: dict[str, Any]) -> None:
        from routers.models import RouterInterface

        if metrics.get('success'):
            router.status = 'online'
            router.uptime = metrics.get('uptime', '')
            router.last_seen = timezone.now()
            router.save(update_fields=['status', 'uptime', 'last_seen', 'updated_at'])

            for iface_data in metrics.get('interfaces', []):
                RouterInterface.objects.update_or_create(
                    router=router,
                    name=iface_data['name'],
                    defaults={
                        'interface_type': iface_data.get('type', ''),
                        'mac_address': iface_data.get('mac_address', ''),
                        'is_running': iface_data.get('running', False),
                        'is_disabled': iface_data.get('disabled', False),
                        'rx_bytes': iface_data.get('rx_bytes', 0),
                        'tx_bytes': iface_data.get('tx_bytes', 0),
                        'rx_rate': iface_data.get('rx_rate', 0),
                        'tx_rate': iface_data.get('tx_rate', 0),
                    },
                )
        else:
            router.status = 'offline'
            router.save(update_fields=['status', 'updated_at'])
