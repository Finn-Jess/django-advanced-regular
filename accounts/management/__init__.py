from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from fleet.models import DroneUnit, SensorPayload
from maintenance.models import ServiceTicket
from missions.models import FlightMission, InspectionSite


class Command(BaseCommand):
    help = 'Creates Flight_Commanders and Field_Technicians admin groups with distinct permissions.'

    def handle(self, *args, **options):
        commanders, _ = Group.objects.get_or_create(name='Flight_Commanders')
        technicians, _ = Group.objects.get_or_create(name='Field_Technicians')

        commander_models = [DroneUnit, SensorPayload, FlightMission, InspectionSite, ServiceTicket]
        commander_perms = Permission.objects.filter(
            content_type__in=[ContentType.objects.get_for_model(m) for m in commander_models]
        )
        commanders.permissions.set(commander_perms)

        tech_ct = ContentType.objects.get_for_model(ServiceTicket)
        drone_ct = ContentType.objects.get_for_model(DroneUnit)
        tech_perms = Permission.objects.filter(
            content_type=tech_ct
        ) | Permission.objects.filter(
            content_type=drone_ct,
            codename__in=['view_droneunit', 'change_droneunit'],
        )
        technicians.permissions.set(tech_perms)

        self.stdout.write(self.style.SUCCESS('Successfully configured Flight_Commanders and Field_Technicians groups.'))