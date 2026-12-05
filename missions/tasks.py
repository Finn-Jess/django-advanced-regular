import asyncio
import logging
import threading
from django.db import close_old_connections
from django.utils import timezone
from .models import FlightMission

logger = logging.getLogger(__name__)


async def _simulate_telemetry_pipeline(mission_id: int) -> None:
    await asyncio.sleep(2.5)
    close_old_connections()
    mission = await asyncio.to_thread(
        lambda: FlightMission.objects.select_related('site').prefetch_related('assigned_drones').get(pk=mission_id)
    )
    drone_count = await asyncio.to_thread(mission.assigned_drones.count)
    timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S UTC')
    mission.status = FlightMission.MissionStatus.COMPLETED
    mission.telemetry_summary = (
        f'[{timestamp}] Async LiDAR & Thermal stitching completed across {drone_count} UAV(s) '
        f'at sector {mission.site.name} (ceiling {mission.site.altitude_limit_meters}m). Zero anomalies flagged.'
    )
    await asyncio.to_thread(mission.save, update_fields=['status', 'telemetry_summary'])
    logger.info('Async telemetry pipeline completed for mission %s', mission.mission_code)


def enqueue_mission_telemetry_processing(mission_id: int) -> None:
    def _runner():
        asyncio.run(_simulate_telemetry_pipeline(mission_id))

    worker = threading.Thread(target=_runner, daemon=True)
    worker.start()