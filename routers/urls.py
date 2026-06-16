from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MikrotikRouterViewSet

router = DefaultRouter()
router.register('', MikrotikRouterViewSet, basename='router')

urlpatterns = [
    path('', include(router.urls)),
]
