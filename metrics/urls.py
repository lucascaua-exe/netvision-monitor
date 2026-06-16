from django.urls import path

from . import views

urlpatterns = [
    path('dashboard/summary/', views.DashboardSummaryView.as_view(), name='api-dashboard-summary'),
    path('routers/<int:router_id>/metrics/', views.RouterMetricsView.as_view(), name='api-router-metrics'),
    path('routers/<int:router_id>/charts/', views.BandwidthChartView.as_view(), name='api-bandwidth-chart'),
    path('routers/<int:router_id>/interfaces/', views.interface_status, name='api-interface-status'),
]
