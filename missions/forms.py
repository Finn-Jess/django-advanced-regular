from django import forms
from .models import FlightMission, InspectionSite


class InspectionSiteForm(forms.ModelForm):
    class Meta:
        model = InspectionSite
        fields = '__all__'
        labels = {
            'altitude_limit_meters': 'Max Legal AGL Altitude (meters)',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pernik East Solar Array'}),
            'sector_type': forms.Select(attrs={'class': 'form-select'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '42.605200'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': '23.037800'}),
            'altitude_limit_meters': forms.NumberInput(attrs={'class': 'form-control', 'min': 10, 'max': 500}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class FlightMissionForm(forms.ModelForm):
    class Meta:
        model = FlightMission
        exclude = ('commander', 'telemetry_summary', 'created_at')
        labels = {
            'mission_code': 'Mission Tracking Code',
            'assigned_drones': 'Assigned UAV Squadron',
            'scheduled_start': 'Launch Window Start',
            'scheduled_end': 'Recovery Window End',
        }
        help_texts = {
            'assigned_drones': 'Select one or more flight-ready drones for this sortie.',
        }
        widgets = {
            'mission_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'MSN-2026-041'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Thermal Panel Row Scan'}),
            'site': forms.Select(attrs={'class': 'form-select'}),
            'assigned_drones': forms.SelectMultiple(attrs={'class': 'form-select', 'size': 4}),
            'scheduled_start': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'scheduled_end': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in ('scheduled_start', 'scheduled_end'):
            self.fields[field].input_formats = ['%Y-%m-%dT%H:%M']
        if self.instance and self.instance.pk:
            self.fields['mission_code'].disabled = True
            self.fields['mission_code'].widget.attrs['class'] += ' bg-light'

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('scheduled_start')
        end = cleaned_data.get('scheduled_end')
        if start and end and end <= start:
            raise forms.ValidationError('Recovery window end must be strictly later than launch window start.')
        return cleaned_data