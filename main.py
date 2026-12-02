"""Backend Execution entrypoint for Glacier Watcher."""

import asyncio
import random
from datetime import UTC, datetime

from config import settings
from core.engine import WarningEngine
from core.simulator import generate_simulated_stream

# Randomly select a monitoring station for this simulation run.
location_id, station_name = random.choice(
        list(settings.MONITORING_STATIONS.items())
)


async def main() -> None:
    """Process telemetry events and emit hazard alerts."""

    print("=" * 65)
    print(" GLACIER WATCHER :: EARLY WARNING ENGINE INITIALISED ")
    print("=" * 65 + "\n")
    print(f" Monitoring Station : {station_name}")
    print(f" Location ID        : {location_id}")
    print("=" * 65 + "\n")

    engine = WarningEngine()
    event_count = 0
    final_event = None

    async for telemetry in generate_simulated_stream(
        location_id=location_id
    ):
        event = engine.evaluate(telemetry)
        final_event = event
        event_count += 1
        
        timestamp_str = (
            datetime.fromtimestamp(event.timestamp, UTC)
            .strftime("%H:%M:%S UTC")
        )

        print(f"[{timestamp_str}] Location: {event.location_id}")
        print(f"  Level  : {event.level.value}")
        print(f"  Detail : {event.message}")
        print(f"  Action : {event.action_required}")
        print("-" * 65)
        
        await asyncio.sleep(settings.SIMULATION_TICK_INTERVAL_SEC)

    print("\n" + "=" * 65)
    print(" GLACIER WATCHER :: SIMULATION COMPLETE ")
    print("=" * 65)

    if final_event:
        print(f" Events Processed  : {event_count}")
        print(f" Final Location    : {final_event.location_id}")
        print(f" Final Alert Level : {final_event.level.value}")

    print("=" * 65)


if __name__ == "__main__":
    asyncio.run(main())