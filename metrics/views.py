from datetime import timedelta

from django.core.cache import cache
from django.db.models import Avg, Sum
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from routers.models import MikrotikRouter

from .models import MetricSnapshot
from .serializers import DashboardSummarySerializer, MetricSnapshotSerializer


class DashboardSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.is_admin_role:
            routers = MikrotikRouter.objects.all()
        else:
            routers = MikrotikRouter.objects.filter(owner=user)

        since = timezone.now() - timedelta(hours=1)
        recent_snapshots = MetricSnapshot.objects.filter(
            router__in=routers,
            timestamp__gte=since,
        )

        summary = {
            'total_routers': routers.count(),
            'online_routers': routers.filter(status='online').count(),
            'offline_routers': routers.filter(status='offline').count(),
            'avg_latency': recent_snapshots.aggregate(v=Avg('latency_ms'))['v'],
            'avg_cpu': recent_snapshots.aggregate(v=Avg('cpu_load'))['v'],
            'total_bandwidth_rx': recent_snapshots.aggregate(v=Sum('total_rx_rate'))['v'] or 0,
            'total_bandwidth_tx': recent_snapshots.aggregate(v=Sum('total_tx_rate'))['v'] or 0,
        }

        serializer = DashboardSummarySerializer(summary)
        return Response(serializer.data)


class RouterMetricsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, router_id):
        user = request.user
        try:
            if user.is_admin_role:
                router = MikrotikRouter.objects.get(id=router_id)
            else:
                router = MikrotikRouter.objects.get(id=router_id, owner=user)
        except MikrotikRouter.DoesNotExist:
            return Response({'error': 'Roteador não encontrado'}, status=status.HTTP_404_NOT_FOUND)

        hours = int(request.query_params.get('hours', 24))
        since = timezone.now() - timedelta(hours=hours)

        snapshots = MetricSnapshot.objects.filter(
            router=router,
            timestamp__gte=since,
        ).prefetch_related('interface_metrics')

        cached = cache.get(f'router_metrics:{router_id}')

        return Response({
            'router': {
                'id': router.id,
                'name': router.name,
                'status': router.status,
                'uptime': router.uptime,
            },
            'live': cached,
            'history': MetricSnapshotSerializer(snapshots, many=True).data,
        })


class BandwidthChartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, router_id):
        user = request.user
        try:
            if user.is_admin_role:
                router = MikrotikRouter.objects.get(id=router_id)
            else:
                router = MikrotikRouter.objects.get(id=router_id, owner=user)
        except MikrotikRouter.DoesNotExist:
            return Response({'error': 'Roteador não encontrado'}, status=status.HTTP_404_NOT_FOUND)

        hours = int(request.query_params.get('hours', 6))
        since = timezone.now() - timedelta(hours=hours)

        snapshots = MetricSnapshot.objects.filter(
            router=router,
            timestamp__gte=since,
        ).order_by('timestamp').values(
            'timestamp', 'total_rx_rate', 'total_tx_rate', 'cpu_load', 'latency_ms',
        )

        labels = []
        rx_data = []
        tx_data = []
        cpu_data = []
        latency_data = []

        for snap in snapshots:
            labels.append(snap['timestamp'].strftime('%H:%M'))
            rx_data.append(snap['total_rx_rate'])
            tx_data.append(snap['total_tx_rate'])
            cpu_data.append(snap['cpu_load'])
            latency_data.append(snap['latency_ms'] or 0)

        return Response({
            'labels': labels,
            'datasets': {
                'rx_rate': rx_data,
                'tx_rate': tx_data,
                'cpu_load': cpu_data,
                'latency_ms': latency_data,
            },
        })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def interface_status(request, router_id):
    user = request.user
    try:
        if user.is_admin_role:
            router = MikrotikRouter.objects.get(id=router_id)
        else:
            router = MikrotikRouter.objects.get(id=router_id, owner=user)
    except MikrotikRouter.DoesNotExist:
        return Response({'error': 'Roteador não encontrado'}, status=status.HTTP_404_NOT_FOUND)

    interfaces = router.interfaces.all().values(
        'name', 'interface_type', 'is_running', 'is_disabled',
        'rx_rate', 'tx_rate', 'rx_bytes', 'tx_bytes',
    )

    return Response(list(interfaces))
