from django.contrib import admin

from .models import MikrotikRouter, RouterInterface


class RouterInterfaceInline(admin.TabularInline):
    model = RouterInterface
    extra = 0
    readonly_fields = ('name', 'interface_type', 'is_running', 'rx_bytes', 'tx_bytes')


@admin.register(MikrotikRouter)
class MikrotikRouterAdmin(admin.ModelAdmin):
    list_display = ('name', 'host', 'status', 'is_active', 'last_seen', 'owner')
    list_filter = ('status', 'is_active')
    search_fields = ('name', 'host')
    inlines = [RouterInterfaceInline]


@admin.register(RouterInterface)
class RouterInterfaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'router', 'is_running', 'rx_rate', 'tx_rate', 'last_updated')
    list_filter = ('is_running', 'router')
