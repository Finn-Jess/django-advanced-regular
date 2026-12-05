from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView
from fleet.models import DroneUnit
from maintenance.models import ServiceTicket
from .forms import FlightMissionForm, InspectionSiteForm
from .models import FlightMission, InspectionSite
from .tasks import enqueue_mission_telemetry_processing


class PublicHomeView(TemplateView):
    template_name = 'missions/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_drones'] = DroneUnit.objects.count()
        context['ready_drones'] = DroneUnit.objects.filter(status=DroneUnit.StatusChoices.READY).count()
        context['active_missions'] = FlightMission.objects.exclude(status=FlightMission.MissionStatus.COMPLETED).count()
        context['sites_count'] = InspectionSite.objects.count()
        return context


class OperationsDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'missions/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['drones'] = DroneUnit.objects.select_related('assigned_operator')[:5]
        context['recent_missions'] = FlightMission.objects.select_related('site', 'commander')[:5]
        context['open_tickets'] = ServiceTicket.objects.filter(is_resolved=False).select_related('drone')[:5]
        context['stats'] = {
            'total_drones': DroneUnit.objects.count(),
            'ready_drones': DroneUnit.objects.filter(status=DroneUnit.StatusChoices.READY).count(),
            'missions_total': FlightMission.objects.count(),
            'open_tickets': ServiceTicket.objects.filter(is_resolved=False).count(),
        }
        return context


class MissionOwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        mission = self.get_object()
        return self.request.user.is_superuser or mission.commander == self.request.user


class FlightMissionListView(ListView):
    model = FlightMission
    template_name = 'missions/mission_list.html'
    context_object_name = 'missions'

    def get_queryset(self):
        qs = super().get_queryset().select_related('site', 'commander').prefetch_related('assigned_drones')
        status = self.request.GET.get('status', '').strip()
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = FlightMission.MissionStatus.choices
        context['current_status'] = self.request.GET.get('status', '')
        return context


class FlightMissionDetailView(DetailView):
    model = FlightMission
    template_name = 'missions/mission_detail.html'
    context_object_name = 'mission'


class FlightMissionCreateView(LoginRequiredMixin, CreateView):
    model = FlightMission
    form_class = FlightMissionForm
    template_name = 'missions/mission_form.html'
    success_url = reverse_lazy('missions:mission_list')

    def form_valid(self, form):
        form.instance.commander = self.request.user
        messages.success(self.request, f'Mission {form.instance.mission_code} scheduled.')
        return super().form_valid(form)


class FlightMissionUpdateView(LoginRequiredMixin, MissionOwnerRequiredMixin, UpdateView):
    model = FlightMission
    form_class = FlightMissionForm
    template_name = 'missions/mission_form.html'

    def get_success_url(self):
        return reverse_lazy('missions:mission_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f'Mission {self.object.mission_code} updated.')
        return super().form_valid(form)


class FlightMissionDeleteView(LoginRequiredMixin, MissionOwnerRequiredMixin, DeleteView):
    model = FlightMission
    template_name = 'missions/mission_confirm_delete.html'
    success_url = reverse_lazy('missions:mission_list')

    def form_valid(self, form):
        messages.warning(self.request, f'Mission {self.object.mission_code} cancelled and deleted.')
        return super().form_valid(form)


class TriggerAsyncTelemetryView(LoginRequiredMixin, View):
    def post(self, request, pk):
        mission = get_object_or_404(FlightMission, pk=pk)
        mission.status = FlightMission.MissionStatus.PROCESSING
        mission.save(update_fields=['status'])
        enqueue_mission_telemetry_processing(mission.pk)
        messages.info(
            request,
            f'Async telemetry processing queued for {mission.mission_code}. Refresh in 3 seconds to view compiled report.',
        )
        return redirect('missions:mission_detail', pk=mission.pk)


class InspectionSiteListView(ListView):
    model = InspectionSite
    template_name = 'missions/site_list.html'
    context_object_name = 'sites'


class InspectionSiteCreateView(LoginRequiredMixin, CreateView):
    model = InspectionSite
    form_class = InspectionSiteForm
    template_name = 'missions/site_form.html'
    success_url = reverse_lazy('missions:site_list')

    def form_valid(self, form):
        messages.success(self.request, f'Inspection sector {form.instance.name} added.')
        return super().form_valid(form)


def custom_404_view(request, exception):
    return render(request, '404.html', status=404)


def custom_500_view(request):
    return render(request, '500.html', status=500)