from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Report
from .tasks import generate_report_task


class ReportSerializer(serializers.ModelSerializer):
    router_name = serializers.CharField(source='router.name', read_only=True, default='Todos')
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = [
            'id', 'title', 'report_type', 'router', 'router_name',
            'status', 'file', 'file_url', 'date_from', 'date_to',
            'created_by', 'created_by_name', 'created_at',
        ]
        read_only_fields = ['status', 'file', 'created_by']

    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
            return obj.file.url
        return None


class ReportViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ReportSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_admin_role:
            return Report.objects.all().select_related('router', 'created_by')
        return Report.objects.filter(created_by=user).select_related('router', 'created_by')

    def perform_create(self, serializer):
        report = serializer.save(created_by=self.request.user)
        generate_report_task.delay(report.id)

    @action(detail=True, methods=['post'])
    def regenerate(self, request, pk=None):
        report = self.get_object()
        generate_report_task.delay(report.id)
        return Response({'message': 'Regeneração iniciada'})
