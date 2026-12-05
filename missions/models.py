from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from fleet.models import DroneUnit


class InspectionSite(models.Model):
    class SectorType(models.TextChoices):
        SOLAR_FARM = 'SOLAR_FARM', 'Solar Photovoltaic Array'
        WIND_TURBINE = 'WIND_TURBINE', 'Offshore / Ridge Wind Farm'
        POWER_GRID = 'POWER_GRID', 'High-Voltage Transmission Corridor'
        BRIDGE = 'BRIDGE', 'Civil Bridge & Viaduct'

    name = models.CharField(max_length=100, unique=True)
    sector_type = models.CharField(max_length=20, choices=SectorType.choices)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    altitude_limit_meters = models.PositiveIntegerField(default=120)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.get_sector_type_display()})'


class FlightMission(models.Model):
    class MissionStatus(models.TextChoices):
        PLANNED = 'PLANNED', 'Scheduled'
        IN_PROGRESS = 'IN_PROGRESS', 'Airborne / Active'
        PROCESSING = 'PROCESSING', 'Async Telemetry Processing'
        COMPLETED = 'COMPLETED', 'Completed & Verified'

    mission_code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=120)
    site = models.ForeignKey(
        InspectionSite,
        on_delete=models.PROTECT,
        related_name='missions',
    )
    commander = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='commanded_missions',
    )
    assigned_drones = models.ManyToManyField(
        DroneUnit,
        related_name='missions',
    )
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField()
    status = models.CharField(
        max_length=15,
        choices=MissionStatus.choices,
        default=MissionStatus.PLANNED,
    )
    telemetry_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_start']

    def clean(self):
        if self.scheduled_start and self.scheduled_end and self.scheduled_end <= self.scheduled_start:
            raise ValidationError({'scheduled_end': 'Mission end window must be after scheduled start.'})

    def __str__(self):
        return f'{self.mission_code}: {self.title}'