from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import OperatorProfile, OperatorUser


class OperatorRegistrationForm(UserCreationForm):
    class Meta:
        model = OperatorUser
        fields = ('username', 'email', 'badge_number', 'role')
        labels = {
            'badge_number': 'Operator Badge ID',
            'role': 'Operational Clearance Role',
        }
        help_texts = {
            'badge_number': 'Assigned fleet badge in format AG-1234.',
        }
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. k_dimitrov'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'operator@aerogrid.io'}),
            'badge_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'AG-2048'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
        }
        error_messages = {
            'badge_number': {
                'unique': 'This badge ID is already registered to another operator.',
            },
            'email': {
                'unique': 'An operator account with this email address already exists.',
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ('password1', 'password2'):
            self.fields[field_name].widget.attrs.update({'class': 'form-control'})


class OperatorLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'})
    )


class OperatorProfileForm(forms.ModelForm):
    badge_number_display = forms.CharField(
        label='Assigned Badge ID (Read-Only)',
        required=False,
        disabled=True,
        widget=forms.TextInput(attrs={'class': 'form-control bg-light'}),
    )

    class Meta:
        model = OperatorProfile
        exclude = ('user', 'updated_at')
        labels = {
            'pilot_license_code': 'Civil Aviation UAS License',
            'flight_hours': 'Logged Flight Hours',
            'base_station': 'Home Hangar / Base Station',
            'bio': 'Operational Notes & Certifications',
            'avatar': 'Operator Profile Photo',
        }
        help_texts = {
            'flight_hours': 'Total verified autonomous & manual flight hours.',
        }
        widgets = {
            'pilot_license_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'BG-UAS-88412'}),
            'flight_hours': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'base_station': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sofia Central Hangar'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Thermal & LiDAR survey specialist...'}),
            'avatar': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields['badge_number_display'].initial = self.instance.user.badge_number

    def clean_flight_hours(self):
        hours = self.cleaned_data.get('flight_hours', 0)
        if hours > 25000:
            raise forms.ValidationError('Logged flight hours cannot exceed 25,000 hours.')
        return hours