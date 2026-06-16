from django.urls import path

from . import views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('routers/', views.RouterListView.as_view(), name='router-list'),
    path('routers/<int:pk>/', views.RouterDetailView.as_view(), name='router-detail'),
    path('reports/', views.ReportsView.as_view(), name='reports'),
]
