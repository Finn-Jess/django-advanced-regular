from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from .forms import OperatorProfileForm
from .models import OperatorProfile, OperatorUser


class AccountsTests(TestCase):
    def setUp(self):
        self.user = OperatorUser.objects.create_user(
            username='pilot_ivan',
            email='ivan@aerogrid.io',
            badge_number='AG-1001',
            role=OperatorUser.RoleChoices.COMMANDER,
            password='StrongPassword123!',
        )

    def test_profile_created_automatically_on_user_registration(self):
        self.assertTrue(OperatorProfile.objects.filter(user=self.user).exists())

    def test_commander_assigned_to_flight_commanders_group(self):
        self.assertTrue(self.user.groups.filter(name='Flight_Commanders').exists())

    def test_init_roles_command_creates_two_groups_with_permissions(self):
        call_command('init_roles')
        commanders = Group.objects.get(name='Flight_Commanders')
        technicians = Group.objects.get(name='Field_Technicians')
        self.assertGreater(commanders.permissions.count(), technicians.permissions.count())

    def test_registration_view_creates_user_and_logs_in(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'tech_elena',
            'email': 'elena@aerogrid.io',
            'badge_number': 'AG-2002',
            'role': OperatorUser.RoleChoices.TECHNICIAN,
            'password1': 'ComplexPass987!',
            'password2': 'ComplexPass987!',
        })
        self.assertRedirects(response, reverse('missions:dashboard'))
        self.assertTrue(OperatorUser.objects.filter(username='tech_elena').exists())

    def test_profile_detail_requires_authentication(self):
        response = self.client.get(reverse('accounts:profile_detail'))
        self.assertEqual(response.status_code, 302)

    def test_profile_form_rejects_excessive_flight_hours(self):
        form = OperatorProfileForm(
            data={'pilot_license_code': 'BG-123', 'flight_hours': 30000, 'base_station': 'Sofia'},
            instance=self.user.profile,
        )
        self.assertFalse(form.is_valid())
        self.assertIn('flight_hours', form.errors)