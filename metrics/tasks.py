import logging

from celery import shared_task
from django.core.cache import cache
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task
def collect_router_metrics(router_id: int) -> dict:
    from metrics.models import InterfaceMetric, MetricSnapshot
    from routers.models import MikrotikRouter
    from routers.services import MikrotikService

    try:
        router = MikrotikRouter.objects.get(id=router_id, is_active=True)
    except MikrotikRouter.DoesNotExist:
        return {'error': 'Roteador não encontrado'}

    service = MikrotikService(
        host=router.host,
        username=router.username,
        password=router.password,
        port=router.port,
        use_ssl=router.use_ssl,
    )

    metrics = service.collect_metrics()
    latency = service.measure_latency()

    MikrotikService.update_router_from_metrics(router, metrics)

    if not metrics.get('success'):
        return {'router_id': router_id, 'success': False, 'error': metrics.get('error')}

    interfaces = metrics.get('interfaces', [])
    total_rx = sum(i.get('rx_rate', 0) for i in interfaces)
    total_tx = sum(i.get('tx_rate', 0) for i in interfaces)

    snapshot = MetricSnapshot.objects.create(
        router=router,
        cpu_load=metrics.get('cpu_load', 0),
        free_memory=metrics.get('free_memory', 0),
        total_memory=metrics.get('total_memory', 0),
        latency_ms=latency,
        total_rx_rate=total_rx,
        total_tx_rate=total_tx,
        uptime=metrics.get('uptime', ''),
    )

    for iface in interfaces:
        InterfaceMetric.objects.create(
            snapshot=snapshot,
            interface_name=iface['name'],
            rx_rate=iface.get('rx_rate', 0),
            tx_rate=iface.get('tx_rate', 0),
            rx_bytes=iface.get('rx_bytes', 0),
            tx_bytes=iface.get('tx_bytes', 0),
            is_running=iface.get('running', False),
        )

    cache_key = f'router_metrics:{router_id}'
    cache.set(cache_key, {
        'cpu_load': snapshot.cpu_load,
        'latency_ms': snapshot.latency_ms,
        'total_rx_rate': snapshot.total_rx_rate,
        'total_tx_rate': snapshot.total_tx_rate,
        'uptime': snapshot.uptime,
        'timestamp': snapshot.timestamp.isoformat(),
        'status': router.status,
    }, timeout=120)

    logger.info('Métricas coletadas para %s', router.name)
    return {'router_id': router_id, 'success': True, 'snapshot_id': snapshot.id}


@shared_task
def collect_all_metrics() -> dict:
    from routers.models import MikrotikRouter

    routers = MikrotikRouter.objects.filter(is_active=True)
    results = []
    for router in routers:
        result = collect_router_metrics.delay(router.id)
        results.append({'router_id': router.id, 'task_id': result.id})

    return {'collected': len(results), 'tasks': results}
