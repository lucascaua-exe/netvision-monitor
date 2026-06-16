from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

admin.site.site_header = 'NETVISION Admin'
admin.site.site_title = 'NETVISION'
admin.site.index_title = 'Painel Administrativo'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('metrics.urls')),
    path('api/routers/', include('routers.urls')),
    path('api/reports/', include('reports.urls')),
    path('', include('dashboard.urls')),
    path('', include('accounts.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
