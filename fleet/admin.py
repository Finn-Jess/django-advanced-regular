from django.contrib import admin
from .models import DroneUnit, SensorPayload


@admin.register(SensorPayload)
class SensorPayloadAdmin(admin.ModelAdmin):
    list_display = ('name', 'sensor_type', 'weight_grams', 'resolution_spec')
    list_filter = ('sensor_type',)
    search_fields = ('name',)


@admin.register(DroneUnit)
class DroneUnitAdmin(admin.ModelAdmin):
    list_display = ('callsign', 'serial_number', 'manufacturer', 'status', 'assigned_operator')
    list_filter = ('status', 'manufacturer')
    search_fields = ('callsign', 'serial_number')
    filter_horizontal = ('installed_sensors',)