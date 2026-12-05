from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models


class OperatorUser(AbstractUser):
    class RoleChoices(models.TextChoices):
        COMMANDER = 'COMMANDER', 'Flight Commander'
        TECHNICIAN = 'TECHNICIAN', 'Field Technician'
        ANALYST = 'ANALYST', 'Telemetry Analyst'

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=RoleChoices.choices,
        default=RoleChoices.TECHNICIAN,
    )
    badge_number = models.CharField(
        max_length=12,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^AG-\d{4,6}$',
                message='Badge number must follow format AG-1234 (4 to 6 digits).',
            )
        ],
    )

    REQUIRED_FIELDS = ['email', 'badge_number']

    def __str__(self):
        return f'{self.username} ({self.badge_number})'


class OperatorProfile(models.Model):
    user = models.OneToOneField(
        OperatorUser,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    pilot_license_code = models.CharField(max_length=30, blank=True, default='UNLICENSED')
    flight_hours = models.PositiveIntegerField(default=0)
    base_station = models.CharField(max_length=80, default='Sofia Central Hangar')
    bio = models.TextField(max_length=400, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Profile for {self.user.username}'