"""Core evaluation engine that processes telemetry feeds and determines risk levels."""

from collections import deque

from config import settings
from models.telemetry import AlertEvent, AlertLevel, TelemetryReadout


class WarningEngine:
    """State machine evaluating multi-modal environmental telemetry."""

    def __init__(self) -> None:
        self._temp_window: deque[float] = deque(maxlen=settings.TELEMETRY_WINDOW_SIZE)
        self.current_alert_level: AlertLevel = AlertLevel.GREEN


    def evaluate(
        self, 
        reading: TelemetryReadout,
        surge_threshold: float = settings.SURGE_WARNING_THRESHOLD_METRES,
        seismic_threshold: float = settings.SEISMIC_COLLAPSE_THRESHOLD_EQ,
        thermal_threshold: float = settings.THERMAL_THAW_THRESHOLD_CELSIUS,
    ) -> AlertEvent:
        """Assess hazard conditions and determine the current alert level."""

        self._temp_window.append(reading.surface_temp_celsius)
        avg_temp = sum(self._temp_window) / len(self._temp_window)

        # Immediate downstream surge (Debris flow arrival)
        surge_delta = reading.river_depth_metres - settings.BASELINE_RIVER_DEPTH_METRES
        if surge_delta >= surge_threshold:
            self.current_alert_level = AlertLevel.RED
            return AlertEvent(
                timestamp=reading.timestamp,
                level=AlertLevel.RED,
                location_id=reading.location_id,
                message=f"Surge detected! Depth: {reading.river_depth_metres:.2f}m (+{surge_delta:.2f}m above baseline).",
                action_required="BROADCAST EMERGENCY EVACUATION ALERTS DOWNSTREAM IMMEDIATELY.",
            )

        # Glacial detachment force impact (Seismic signature)
        if reading.seismic_magnitude_eq >= seismic_threshold:
            self.current_alert_level = AlertLevel.ORANGE
            return AlertEvent(
                timestamp=reading.timestamp,
                level=AlertLevel.ORANGE,
                location_id=reading.location_id,
                message=f"High-mass impact force registered (Seismic equiv: M{reading.seismic_magnitude_eq:.1f}).",
                action_required="CLOSE HYDROPOWER GATES AND WARN BORDER POST CHECKPOINTS.",
            )

        # Thermal thaw accumulation (Precursor warning)
        if avg_temp >= thermal_threshold:
            self.current_alert_level = AlertLevel.YELLOW
            return AlertEvent(
                timestamp=reading.timestamp,
                level=AlertLevel.YELLOW,
                location_id=reading.location_id,
                message=f"Persistent thermal anomaly: {avg_temp:.1f}°C moving average.",
                action_required="INCREASE SENSOR SAMPLING RATE & SCHEDULE SATELLITE RADAR PASS.",
            )

        # Nominal operations
        self.current_alert_level = AlertLevel.GREEN
        return AlertEvent(
            timestamp=reading.timestamp,
            level=AlertLevel.GREEN,
            location_id=reading.location_id,
            message="Sensors within nominal operational limits.",
            action_required="Standard Monitoring.",
        )