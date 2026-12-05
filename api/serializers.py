from rest_framework import serializers
from fleet.models import DroneUnit, SensorPayload
from maintenance.models import ServiceTicket
from missions.models import FlightMission


class SensorPayloadSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorPayload
        fields = ('id', 'name', 'sensor_type', 'weight_grams', 'resolution_spec')


class DroneUnitSerializer(serializers.ModelSerializer):
    installed_sensors = SensorPayloadSerializer(many=True, read_only=True)
    operator_username = serializers.CharField(source='assigned_operator.username', read_only=True)

    class Meta:
        model = DroneUnit
        fields = (
            'id',
            'callsign',
            'serial_number',
            'manufacturer',
            'max_flight_minutes',
            'max_payload_grams',
            'status',
            'operator_username',
            'installed_sensors',
        )


class FlightMissionSerializer(serializers.ModelSerializer):
    site_name = serializers.CharField(source='site.name', read_only=True)
    commander_username = serializers.CharField(source='commander.username', read_only=True)

    class Meta:
        model = FlightMission
        fields = (
            'id',
            'mission_code',
            'title',
            'site',
            'site_name',
            'commander_username',
            'assigned_drones',
            'scheduled_start',
            'scheduled_end',
            'status',
            'telemetry_summary',
        )
        read_only_fields = ('telemetry_summary',)


class ServiceTicketSerializer(serializers.ModelSerializer):
    drone_callsign = serializers.CharField(source='drone.callsign', read_only=True)

    class Meta:
        model = ServiceTicket
        fields = ('id', 'drone', 'drone_callsign', 'issue_title', 'priority', 'is_resolved', 'created_at')