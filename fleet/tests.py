from django.test import TestCase
from django.urls import reverse
from accounts.models import OperatorUser
from .forms import DroneUnitForm
from .models import DroneUnit, SensorPayload


class FleetTests(TestCase):
    def setUp(self):
        self.operator = OperatorUser.objects.create_user(
            username='cmd_georgi',
            email='georgi@aerogrid.io',
            badge_number='AG-3003',
            password='StrongPassword123!',
        )
        self.lidar = SensorPayload.objects.create(
            name='LiDAR-X1',
            sensor_type=SensorPayload.SensorType.LIDAR,
            weight_grams=900,
            resolution_spec='300k pts/s',
        )
        self.thermal = SensorPayload.objects.create(
            name='Thermal-T2',
            sensor_type=SensorPayload.SensorType.THERMAL,
            weight_grams=600,
            resolution_spec='640x512',
        )
        self.drone = DroneUnit.objects.create(
            callsign='RAVEN-01',
            serial_number='UAV-11111',
            manufacturer='AeroDynamics',
            max_flight_minutes=55,
            max_payload_grams=1200,
            assigned_operator=self.operator,
        )

    def test_drone_list_public_access_and_search_filter(self):
        response = self.client.get(reverse('fleet:drone_list'), {'q': 'RAVEN'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'RAVEN-01')

    def test_drone_form_rejects_overweight_sensor_combination(self):
        form = DroneUnitForm(data={
            'callsign': 'HAWK-02',
            'serial_number': 'UAV-22222',
            'manufacturer': 'SkyTech',
            'max_flight_minutes': 45,
            'max_payload_grams': 1200,
            'status': DroneUnit.StatusChoices.READY,
            'installed_sensors': [self.lidar.pk, self.thermal.pk],  # 1500g > 1200g
        })
        self.assertFalse(form.is_valid())

    def test_drone_update_disables_serial_number_field(self):
        form = DroneUnitForm(instance=self.drone)
        self.assertTrue(form.fields['serial_number'].disabled)

    def test_authenticated_user_can_create_drone(self):
        self.client.force_login(self.operator)
        response = self.client.post(reverse('fleet:drone_create'), {
            'callsign': 'EAGLE-03',
            'serial_number': 'UAV-33333',
            'manufacturer': 'AeroDynamics',
            'max_flight_minutes': 60,
            'max_payload_grams': 2000,
            'status': DroneUnit.StatusChoices.READY,
        })
        self.assertRedirects(response, reverse('fleet:drone_list'))
        self.assertTrue(DroneUnit.objects.filter(callsign='EAGLE-03').exists())

    def test_authenticated_user_can_delete_drone(self):
        self.client.force_login(self.operator)
        response = self.client.post(reverse('fleet:drone_delete', kwargs={'pk': self.drone.pk}))
        self.assertRedirects(response, reverse('fleet:drone_list'))
        self.assertFalse(DroneUnit.objects.filter(pk=self.drone.pk).exists())

    def test_api_drones_endpoint_returns_json_list(self):
        response = self.client.get(reverse('api:drone_list_api'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]['callsign'], 'RAVEN-01')