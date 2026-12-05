from django import forms
from .models import DroneUnit, SensorPayload


class SensorPayloadForm(forms.ModelForm):
    class Meta:
        model = SensorPayload
        exclude = ('created_at',)
        labels = {
            'name': 'Sensor Module Designation',
            'sensor_type': 'Spectral / Imaging Class',
            'weight_grams': 'Module Mass (grams)',
            'resolution_spec': 'Resolution & Sampling Rate',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Zenmuse L2 LiDAR'}),
            'sensor_type': forms.Select(attrs={'class': 'form-select'}),
            'weight_grams': forms.NumberInput(attrs={'class': 'form-control', 'min': 50}),
            'resolution_spec': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '240,000 pts/sec'}),
        }


class DroneUnitForm(forms.ModelForm):
    class Meta:
        model = DroneUnit
        exclude = ('created_at',)
        labels = {
            'callsign': 'Aircraft Callsign',
            'serial_number': 'Airframe Serial Number',
            'max_flight_minutes': 'Max Flight Endurance (min)',
            'max_payload_grams': 'Max Takeoff Payload (g)',
            'installed_sensors': 'Mounted Sensor Payloads',
        }
        help_texts = {
            'serial_number': 'Format: UAV-XXXXX (locked once registered).',
            'installed_sensors': 'Hold Ctrl/Cmd to mount multiple sensors within max payload capacity.',
        }
        widgets = {
            'callsign': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'FALCON-01'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'UAV-9041A'}),
            'manufacturer': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'AeroDynamics Corp'}),
            'max_flight_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': 10}),
            'max_payload_grams': forms.NumberInput(attrs={'class': 'form-control', 'min': 100}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'assigned_operator': forms.Select(attrs={'class': 'form-select'}),
            'installed_sensors': forms.SelectMultiple(attrs={'class': 'form-select', 'size': 4}),
            'blueprint_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['serial_number'].disabled = True
            self.fields['serial_number'].widget.attrs['class'] += ' bg-light'

    def clean(self):
        cleaned_data = super().clean()
        max_payload = cleaned_data.get('max_payload_grams')
        sensors = cleaned_data.get('installed_sensors')
        if max_payload and sensors:
            total_sensor_weight = sum(s.weight_grams for s in sensors)
            if total_sensor_weight > max_payload:
                raise forms.ValidationError(
                    f'Selected sensors weigh {total_sensor_weight}g, exceeding airframe limit of {max_payload}g.'
                )
        return cleaned_data