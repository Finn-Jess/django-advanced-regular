from django.contrib import admin
from .models import FlightMission, InspectionSite


@admin.register(InspectionSite)
class InspectionSiteAdmin(admin.ModelAdmin):
    list_display = ('name', 'sector_type', 'latitude', 'longitude', 'altitude_limit_meters')
    list_filter = ('sector_type',)


@admin.register(FlightMission)
class FlightMissionAdmin(admin.ModelAdmin):
    list_display = ('mission_code', 'title', 'site', 'commander', 'status', 'scheduled_start')
    list_filter = ('status', 'site')
    filter_horizontal = ('assigned_drones',)