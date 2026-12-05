from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from fleet.models import DroneUnit


class ServiceTicket(models.Model):
    class PriorityChoices(models.TextChoices):
        LOW = 'LOW', 'Low — Routine Calibration'
        MEDIUM = 'MEDIUM', 'Medium — Scheduled Component Check'
        CRITICAL = 'CRITICAL', 'Critical — Ground Aircraft Immediately'

    drone = models.ForeignKey(
        DroneUnit,
        on_delete=models.CASCADE,
        related_name='service_tickets',
    )
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reported_tickets',
    )
    issue_title = models.CharField(max_length=120)
    priority = models.CharField(
        max_length=12,
        choices=PriorityChoices.choices,
        default=PriorityChoices.MEDIUM,
    )
    diagnostics_notes = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['is_resolved', '-created_at']

    def __str__(self):
        return f'#{self.pk} {self.issue_title} ({self.drone.callsign})'


class TelemetryLog(models.Model):
    drone = models.ForeignKey(
        DroneUnit,
        on_delete=models.CASCADE,
        related_name='telemetry_logs',
    )
    battery_health_pct = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    motor_temp_celsius = models.DecimalField(max_digits=5, decimal_places=1)
    firmware_version = models.CharField(max_length=25, default='v4.2.1-AG')
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-recorded_at']

    def __str__(self):
        return f'{self.drone.callsign} @ {self.recorded_at:%Y-%m-%d %H:%M}'