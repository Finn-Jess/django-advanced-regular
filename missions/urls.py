from django.urls import path
from .views import (
    FlightMissionCreateView,
    FlightMissionDeleteView,
    FlightMissionDetailView,
    FlightMissionListView,
    FlightMissionUpdateView,
    InspectionSiteCreateView,
    InspectionSiteListView,
    OperationsDashboardView,
    PublicHomeView,
    TriggerAsyncTelemetryView,
)

app_name = 'missions'

urlpatterns = [
    path('', PublicHomeView.as_view(), name='home'),
    path('dashboard/', OperationsDashboardView.as_view(), name='dashboard'),
    path('missions/', FlightMissionListView.as_view(), name='mission_list'),
    path('missions/create/', FlightMissionCreateView.as_view(), name='mission_create'),
    path('missions/<int:pk>/', FlightMissionDetailView.as_view(), name='mission_detail'),
    path('missions/<int:pk>/edit/', FlightMissionUpdateView.as_view(), name='mission_edit'),
    path('missions/<int:pk>/delete/', FlightMissionDeleteView.as_view(), name='mission_delete'),
    path('missions/<int:pk>/process-telemetry/', TriggerAsyncTelemetryView.as_view(), name='mission_process_telemetry'),
    path('sites/', InspectionSiteListView.as_view(), name='site_list'),
    path('sites/create/', InspectionSiteCreateView.as_view(), name='site_create'),
]