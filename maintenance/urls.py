from django.urls import path
from .views import (
    ServiceTicketCreateView,
    ServiceTicketDeleteView,
    ServiceTicketDetailView,
    ServiceTicketListView,
    ServiceTicketUpdateView,
)

app_name = 'maintenance'

urlpatterns = [
    path('', ServiceTicketListView.as_view(), name='ticket_list'),
    path('create/', ServiceTicketCreateView.as_view(), name='ticket_create'),
    path('<int:pk>/', ServiceTicketDetailView.as_view(), name='ticket_detail'),
    path('<int:pk>/edit/', ServiceTicketUpdateView.as_view(), name='ticket_edit'),
    path('<int:pk>/delete/', ServiceTicketDeleteView.as_view(), name='ticket_delete'),
]