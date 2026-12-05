from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models


class SensorPayload(models.Model):
    class SensorType(models.TextChoices):
        LIDAR = 'LIDAR', '3D LiDAR Scanner'
        THERMAL = 'THERMAL', 'Radiometric Thermal Camera'
        MULTISPECTRAL = 'MULTISPECTRAL', 'Multispectral Agricultural Array'
        OPTICAL_4K = 'OPTICAL_4K', '8K Optical Zoom Gimbal'

    name = models.CharField(max_length=80, unique=True)
    sensor_type = models.CharField(max_length=20, choices=SensorType.choices)
    weight_grams = models.PositiveIntegerField(validators=[MinValueValidator(50)])
    resolution_spec = models.CharField(max_length=60, help_text='e.g. 640x512px @ 30Hz')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.get_sensor_type_display()})'


class DroneUnit(models.Model):
    class StatusChoices(models.TextChoices):
        READY = 'READY', 'Flight Ready'
        DEPLOYED = 'DEPLOYED', 'Active Mission'
        MAINTENANCE = 'MAINTENANCE', 'In Maintenance'
        RETIRED = 'RETIRED', 'Decommissioned'

    callsign = models.CharField(max_length=40, unique=True)
    serial_number = models.CharField(
        max_length=20,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^UAV-[A-Z0-9]{5,10}$',
                message='Serial number must match UAV-XXXXX (uppercase letters/digits).',
            )
        ],
    )
    manufacturer = models.CharField(max_length=60)
    max_flight_minutes = models.PositiveIntegerField(validators=[MinValueValidator(10)])
    max_payload_grams = models.PositiveIntegerField(validators=[MinValueValidator(100)])
    status = models.CharField(
        max_length=15,
        choices=StatusChoices.choices,
        default=StatusChoices.READY,
    )
    assigned_operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_drones',
    )
    installed_sensors = models.ManyToManyField(
        SensorPayload,
        blank=True,
        related_name='mounted_on_drones',
    )
    blueprint_image = models.ImageField(upload_to='drones/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['callsign']

    def clean(self):
        if self.max_flight_minutes and self.max_flight_minutes > 480:
            raise ValidationError({'max_flight_minutes': 'Battery endurance cannot exceed 480 minutes.'})

    @property
    def current_payload_weight(self):
        return sum(s.weight_grams for s in self.installed_sensors.all())

    def __str__(self):
        return f'{self.callsign} [{self.serial_number}]'