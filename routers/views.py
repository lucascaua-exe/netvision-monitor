from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import MikrotikRouter
from .serializers import MikrotikRouterListSerializer, MikrotikRouterSerializer
from .services import MikrotikService


class MikrotikRouterViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin_role:
            return MikrotikRouter.objects.all().prefetch_related('interfaces')
        return MikrotikRouter.objects.filter(owner=user).prefetch_related('interfaces')

    def get_serializer_class(self):
        if self.action == 'list':
            return MikrotikRouterListSerializer
        return MikrotikRouterSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'])
    def test_connection(self, request, pk=None):
        router = self.get_object()
        service = MikrotikService(
            host=router.host,
            username=router.username,
            password=router.password,
            port=router.port,
            use_ssl=router.use_ssl,
        )
        result = service.test_connection()
        return Response(result, status=status.HTTP_200_OK if result['success'] else status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def collect_now(self, request, pk=None):
        if not request.user.can_manage_routers:
            return Response({'error': 'Sem permissão'}, status=status.HTTP_403_FORBIDDEN)

        router = self.get_object()
        from metrics.tasks import collect_router_metrics

        collect_router_metrics.delay(router.id)
        return Response({'message': 'Coleta iniciada'})
