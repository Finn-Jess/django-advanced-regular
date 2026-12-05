from datetime import timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import OperatorUser
from fleet.models import DroneUnit
from maintenance.models import ServiceTicket
from .forms import FlightMissionForm
from .models import FlightMission, InspectionSite


class MissionsAndMaintenanceTests(TestCase):
    def setUp(self):
        self.commander = OperatorUser.objects.create_user(
            username='cmd_maria',
            email='maria@aerogrid.io',
            badge_number='AG-4004',
            role=OperatorUser.RoleChoices.COMMANDER,
            password='StrongPassword123!',
        )
        self.other_user = OperatorUser.objects.create_user(
            username='tech_petar',
            email='petar@aerogrid.io',
            badge_number='AG-5005',
            password='StrongPassword123!',
        )
        self.drone = DroneUnit.objects.create(
            callsign='ORION-07',
            serial_number='UAV-77777',
            manufacturer='AeroDynamics',
            max_flight_minutes=50,
            max_payload_grams=1500,
        )
        self.site = InspectionSite.objects.create(
            name='Plovdiv Solar Park',
            sector_type=InspectionSite.SectorType.SOLAR_FARM,
            latitude='42.135400',
            longitude='24.745300',
        )
        now = timezone.now()
        self.mission = FlightMission.objects.create(
            mission_code='MSN-2026-001',
            title='Array Thermal Sweep',
            site=self.site,
            commander=self.commander,
            scheduled_start=now + timedelta(hours=1),
            scheduled_end=now + timedelta(hours=3),
        )
        self.mission.assigned_drones.add(self.drone)

    def test_mission_form_rejects_end_before_start(self):
        now = timezone.now()
        form = FlightMissionForm(data={
            'mission_code': 'MSN-2026-002',
            'title': 'Invalid Time Window',
            'site': self.site.pk,
            'assigned_drones': [self.drone.pk],
            'scheduled_start': (now + timedelta(hours=4)).strftime('%Y-%m-%dT%H:%M'),
            'scheduled_end': (now + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M'),
            'status': FlightMission.MissionStatus.PLANNED,
        })
        self.assertFalse(form.is_valid())

    def test_non_owner_cannot_edit_another_commanders_mission(self):
        self.client.force_login(self.other_user)
        response = self.client.get(reverse('missions:mission_edit', kwargs={'pk': self.mission.pk}))
        self.assertEqual(response.status_code, 403)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('missions:dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_critical_service_ticket_grounds_drone_to_maintenance(self):
        self.client.force_login(self.commander)
        self.client.post(reverse('maintenance:ticket_create'), {
            'drone': self.drone.pk,
            'issue_title': 'ESC Overheating',
            'priority': ServiceTicket.PriorityChoices.CRITICAL,
            'diagnostics_notes': 'Motor 3 ESC exceeds thermal threshold.',
            'is_resolved': False,
        })
        self.drone.refresh_from_db()
        self.assertEqual(self.drone.status, DroneUnit.StatusChoices.MAINTENANCE)

    def test_api_mission_creation_requires_authentication(self):
        response = self.client.post(reverse('api:mission_list_api'), {'mission_code': 'MSN-999'})
        self.assertEqual(response.status_code, 403)

    def test_custom_404_template_rendered(self):
        response = self.client.get('/non-existent-airspace-sector/')
        self.assertEqual(response.status_code, 404)