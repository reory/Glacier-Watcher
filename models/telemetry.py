"""Data models for sensor readings, alert states, and event notifications."""

from dataclasses import dataclass
from enum import Enum


class AlertLevel(Enum):
    """Alert severity levels for hazard monitoring."""

    GREEN = "NORMAL"
    YELLOW = "ADVISORY: Thermal Anomaly / Accelerated Thaw"
    ORANGE = "WARNING: Glacial Detachment / Impact Detected"
    RED = "EVACUATE: Immediate River Surge In Progress"


@dataclass(frozen=True)
class TelemetryReadout:
    """Telemetry data captured from monitoring sensors."""

    timestamp: float
    surface_temp_celsius: float
    seismic_magnitude_eq: float
    river_depth_metres: float
    location_id: str = "LANGTANG_ZONE_01"


@dataclass(frozen=True)
class AlertEvent:
    """Alert information generated from telemetry analysis."""

    timestamp: float
    level: AlertLevel
    location_id: str
    message: str
    action_required: str