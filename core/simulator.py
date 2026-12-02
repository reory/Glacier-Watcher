"""Simulates sensor streams based on the August 2026 Nepal event timeline."""

import time
from collections.abc import AsyncGenerator
from enum import Enum

from models.telemetry import TelemetryReadout


class ScenarioPreset(str, Enum):
    """Predefined hazard simulation scenarios."""

    BASELINE = "Nominal Baseline"
    THERMAL_THAW = "Accelerated Thaw"
    SEISMIC_COLLAPSE = "Seismic Detachment"
    LAKE_BURST = "Downstream Lake Burst"


async def generate_simulated_stream(
    scenario: ScenarioPreset = ScenarioPreset.LAKE_BURST,
    location_id: str = "LANGTANG_ZONE_01",
) -> AsyncGenerator[TelemetryReadout, None]:
    """
    Generates a sequence mimicking normal conditions, 
    thaw, collapse, and river surge.
    """

    now = time.time()
    
    if scenario == ScenarioPreset.BASELINE:
        scenarios = [
            # Normal baseline
            TelemetryReadout(
            now + i,
            surface_temp_celsius=3.5, 
            seismic_magnitude_eq=0.1, 
            river_depth_metres=2.1,
            location_id=location_id,
            )
            for i in range(4)
        ]

    elif scenario == ScenarioPreset.THERMAL_THAW:
        scenarios = [
            TelemetryReadout(
                now, 
                surface_temp_celsius=3.5,
                seismic_magnitude_eq=0.1,
                river_depth_metres=2.1,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 1, 
                surface_temp_celsius=14.2,
                seismic_magnitude_eq=0.4,
                river_depth_metres=2.2,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 2,
                surface_temp_celsius=15.8,
                seismic_magnitude_eq=0.5,
                river_depth_metres=2.4,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 3,
                surface_temp_celsius=16.5,
                seismic_magnitude_eq=0.3,
                river_depth_metres=2.6,
                location_id=location_id,
            ),
        ]

    elif scenario == ScenarioPreset.SEISMIC_COLLAPSE:
        scenarios = [
            TelemetryReadout(
                now,
                surface_temp_celsius=3.5,
                seismic_magnitude_eq=0.1,
                river_depth_metres=2.1,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 1,
                surface_temp_celsius=4.0,
                seismic_magnitude_eq=5.2,
                river_depth_metres=2.3,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 2,
                surface_temp_celsius=3.8,
                seismic_magnitude_eq=5.8,
                river_depth_metres=2.6,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 3,
                surface_temp_celsius=3.5,
                seismic_magnitude_eq=1.1,
                river_depth_metres=2.8,
                location_id=location_id,
            ),
        ]
    # Back to the default Downstream Lakeburst.
    else:
        scenarios = [
            TelemetryReadout(
                now, 
                surface_temp_celsius=3.5, 
                seismic_magnitude_eq=0.1, 
                river_depth_metres=2.1,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 1, 
                surface_temp_celsius=14.2, 
                seismic_magnitude_eq=0.4, 
                river_depth_metres=2.2,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 2, 
                surface_temp_celsius=14.5, 
                seismic_magnitude_eq=5.2, 
                river_depth_metres=2.7,
                location_id=location_id,
            ),
            TelemetryReadout(
                now + 3, 
                surface_temp_celsius=12.0, 
                seismic_magnitude_eq=0.9, 
                river_depth_metres=7.8,
                location_id=location_id,
            ),
        ]

    for readout in scenarios:
        yield readout