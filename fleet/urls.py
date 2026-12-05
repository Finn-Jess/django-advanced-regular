from django.urls import path
from .views import (
    DroneCreateView,
    DroneDeleteView,
    DroneDetailView,
    DroneListView,
    DroneUpdateView,
    SensorCreateView,
    SensorListView,
)

app_name = 'fleet'

urlpatterns = [
    path('', DroneListView.as_view(), name='drone_list'),
    path('create/', DroneCreateView.as_view(), name='drone_create'),
    path('<int:pk>/', DroneDetailView.as_view(), name='drone_detail'),
    path('<int:pk>/edit/', DroneUpdateView.as_view(), name='drone_edit'),
    path('<int:pk>/delete/', DroneDeleteView.as_view(), name='drone_delete'),
    path('sensors/', SensorListView.as_view(), name='sensor_list'),
    path('sensors/create/', SensorCreateView.as_view(), name='sensor_create'),
]