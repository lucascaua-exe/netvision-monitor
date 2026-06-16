from django.contrib import admin

from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'report_type', 'router', 'status', 'created_by', 'created_at')
    list_filter = ('status', 'report_type')
