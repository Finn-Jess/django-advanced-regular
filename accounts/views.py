from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from .forms import OperatorLoginForm, OperatorProfileForm, OperatorRegistrationForm
from .models import OperatorProfile, OperatorUser


class OperatorRegisterView(CreateView):
    model = OperatorUser
    form_class = OperatorRegistrationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('missions:dashboard')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, f'Welcome aboard, {self.object.username}!')
        return response


class OperatorLoginView(LoginView):
    authentication_form = OperatorLoginForm
    template_name = 'accounts/login.html'


class OperatorLogoutView(LogoutView):
    next_page = reverse_lazy('missions:home')


class OperatorProfileDetailView(LoginRequiredMixin, DetailView):
    model = OperatorProfile
    template_name = 'accounts/profile_detail.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        profile, _ = OperatorProfile.objects.get_or_create(user=self.request.user)
        return profile


class OperatorProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = OperatorProfile
    form_class = OperatorProfileForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('accounts:profile_detail')

    def get_object(self, queryset=None):
        profile, _ = OperatorProfile.objects.get_or_create(user=self.request.user)
        return profile

    def form_valid(self, form):
        messages.success(self.request, 'Operator profile updated successfully.')
        return super().form_valid(form)