from rest_framework import generics, permissions
from fleet.models import DroneUnit
from maintenance.models import ServiceTicket
from missions.models import FlightMission
from .permissions import IsCommanderOrReadOnly
from .serializers import DroneUnitSerializer, FlightMissionSerializer, ServiceTicketSerializer


class DroneApiListCreateView(generics.ListCreateAPIView):
    queryset = DroneUnit.objects.select_related('assigned_operator').prefetch_related('installed_sensors')
    serializer_class = DroneUnitSerializer
    permission_classes = [IsCommanderOrReadOnly]


class DroneApiDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = DroneUnit.objects.all()
    serializer_class = DroneUnitSerializer
    permission_classes = [IsCommanderOrReadOnly]


class MissionApiListCreateView(generics.ListCreateAPIView):
    queryset = FlightMission.objects.select_related('site', 'commander').prefetch_related('assigned_drones')
    serializer_class = FlightMissionSerializer
    permission_classes = [IsCommanderOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(commander=self.request.user)


class ServiceTicketApiListView(generics.ListAPIView):
    queryset = ServiceTicket.objects.select_related('drone')
    serializer_class = ServiceTicketSerializer
    permission_classes = [permissions.IsAuthenticated]