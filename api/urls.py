from django.urls import path
from .views import (
    DroneApiDetailView,
    DroneApiListCreateView,
    MissionApiListCreateView,
    ServiceTicketApiListView,
)

app_name = 'api'

urlpatterns = [
    path('drones/', DroneApiListCreateView.as_view(), name='drone_list_api'),
    path('drones/<int:pk>/', DroneApiDetailView.as_view(), name='drone_detail_api'),
    path('missions/', MissionApiListCreateView.as_view(), name='mission_list_api'),
    path('tickets/', ServiceTicketApiListView.as_view(), name='ticket_list_api'),
]