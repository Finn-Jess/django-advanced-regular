from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from fleet.models import DroneUnit
from .forms import ServiceTicketForm
from .models import ServiceTicket


class TicketOwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        ticket = self.get_object()
        return self.request.user.is_superuser or ticket.reported_by == self.request.user


class ServiceTicketListView(LoginRequiredMixin, ListView):
    model = ServiceTicket
    template_name = 'maintenance/ticket_list.html'
    context_object_name = 'tickets'

    def get_queryset(self):
        return super().get_queryset().select_related('drone', 'reported_by')


class ServiceTicketDetailView(LoginRequiredMixin, DetailView):
    model = ServiceTicket
    template_name = 'maintenance/ticket_detail.html'
    context_object_name = 'ticket'


class ServiceTicketCreateView(LoginRequiredMixin, CreateView):
    model = ServiceTicket
    form_class = ServiceTicketForm
    template_name = 'maintenance/ticket_form.html'
    success_url = reverse_lazy('maintenance:ticket_list')

    def form_valid(self, form):
        form.instance.reported_by = self.request.user
        if form.instance.priority == ServiceTicket.PriorityChoices.CRITICAL and not form.instance.is_resolved:
            drone = form.instance.drone
            drone.status = DroneUnit.StatusChoices.MAINTENANCE
            drone.save(update_fields=['status'])
        messages.success(self.request, 'Maintenance service ticket logged.')
        return super().form_valid(form)


class ServiceTicketUpdateView(LoginRequiredMixin, TicketOwnerRequiredMixin, UpdateView):
    model = ServiceTicket
    form_class = ServiceTicketForm
    template_name = 'maintenance/ticket_form.html'

    def get_success_url(self):
        return reverse_lazy('maintenance:ticket_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Service ticket updated.')
        return super().form_valid(form)


class ServiceTicketDeleteView(LoginRequiredMixin, TicketOwnerRequiredMixin, DeleteView):
    model = ServiceTicket
    template_name = 'maintenance/ticket_confirm_delete.html'
    success_url = reverse_lazy('maintenance:ticket_list')

    def form_valid(self, form):
        messages.warning(self.request, 'Service ticket deleted.')
        return super().form_valid(form)