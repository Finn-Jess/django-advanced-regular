from django.contrib import admin
from .models import ServiceTicket, TelemetryLog


@admin.register(ServiceTicket)
class ServiceTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'issue_title', 'drone', 'priority', 'is_resolved', 'reported_by')
    list_filter = ('priority', 'is_resolved')


@admin.register(TelemetryLog)
class TelemetryLogAdmin(admin.ModelAdmin):
    list_display = ('drone', 'battery_health_pct', 'motor_temp_celsius', 'firmware_version', 'recorded_at')