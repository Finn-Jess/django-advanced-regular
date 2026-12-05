from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from .forms import DroneUnitForm, SensorPayloadForm
from .models import DroneUnit, SensorPayload


class DroneListView(ListView):
    model = DroneUnit
    template_name = 'fleet/drone_list.html'
    context_object_name = 'drones'

    def get_queryset(self):
        queryset = super().get_queryset().select_related('assigned_operator').prefetch_related('installed_sensors')
        query = self.request.GET.get('q', '').strip()
        status_filter = self.request.GET.get('status', '').strip()
        if query:
            queryset = queryset.filter(
                Q(callsign__icontains=query)
                | Q(serial_number__icontains=query)
                | Q(manufacturer__icontains=query)
            )
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = DroneUnit.StatusChoices.choices
        context['current_query'] = self.request.GET.get('q', '')
        context['current_status'] = self.request.GET.get('status', '')
        return context


class DroneDetailView(DetailView):
    model = DroneUnit
    template_name = 'fleet/drone_detail.html'
    context_object_name = 'drone'


class DroneCreateView(LoginRequiredMixin, CreateView):
    model = DroneUnit
    form_class = DroneUnitForm
    template_name = 'fleet/drone_form.html'
    success_url = reverse_lazy('fleet:drone_list')

    def form_valid(self, form):
        if not form.instance.assigned_operator:
            form.instance.assigned_operator = self.request.user
        messages.success(self.request, f'Drone {form.instance.callsign} registered to fleet.')
        return super().form_valid(form)


class DroneUpdateView(LoginRequiredMixin, UpdateView):
    model = DroneUnit
    form_class = DroneUnitForm
    template_name = 'fleet/drone_form.html'

    def get_success_url(self):
        return reverse_lazy('fleet:drone_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f'Drone {self.object.callsign} configuration updated.')
        return super().form_valid(form)


class DroneDeleteView(LoginRequiredMixin, DeleteView):
    model = DroneUnit
    template_name = 'fleet/drone_confirm_delete.html'
    success_url = reverse_lazy('fleet:drone_list')

    def form_valid(self, form):
        messages.warning(self.request, f'Drone {self.object.callsign} removed from active registry.')
        return super().form_valid(form)


class SensorListView(ListView):
    model = SensorPayload
    template_name = 'fleet/sensor_list.html'
    context_object_name = 'sensors'


class SensorCreateView(LoginRequiredMixin, CreateView):
    model = SensorPayload
    form_class = SensorPayloadForm
    template_name = 'fleet/sensor_form.html'
    success_url = reverse_lazy('fleet:sensor_list')

    def form_valid(self, form):
        messages.success(self.request, f'Sensor payload {form.instance.name} added.')
        return super().form_valid(form)