from django import forms
from .models import ServiceTicket


class ServiceTicketForm(forms.ModelForm):
    class Meta:
        model = ServiceTicket
        exclude = ('reported_by', 'created_at')
        labels = {
            'drone': 'Affected UAV Unit',
            'issue_title': 'Fault / Inspection Summary',
            'diagnostics_notes': 'Technician Diagnostics & Action Plan',
            'is_resolved': 'Mark Ticket Resolved & Airworthy',
        }
        widgets = {
            'drone': forms.Select(attrs={'class': 'form-select'}),
            'issue_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Gimbal pitch motor vibration'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'diagnostics_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_resolved': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }