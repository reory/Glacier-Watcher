"""Reflex Web App Dashboard with Real-Time Recharts Visualisations."""

import asyncio
import csv
import io
from datetime import UTC, datetime

import reflex as rx

from config import settings
from core.engine import WarningEngine
from core.notifier import NotificationDispatcher
from core.simulator import ScenarioPreset, generate_simulated_stream
from models.telemetry import AlertLevel


class DashboardState(rx.State):
    """
    Reactive state engine managing 
    real-time telemetry metrics and visual series history.
    """

    is_monitoring: bool = False
    location_id: str = "LANGTANG_ZONE_01"
    station_options: tuple[str, ...] = tuple(
        settings.MONITORING_STATIONS.values()
    )
    selected_station: str = "Langtang Valley"
    
    # Telemetry metrics
    surface_temp: float = 0.0
    seismic_mag: float = 0.0
    river_depth: float = settings.BASELINE_RIVER_DEPTH_METRES

    # Configure risk thresholds
    surge_threshold: float = settings.SURGE_WARNING_THRESHOLD_METRES
    seismic_threshold: float = settings.SEISMIC_COLLAPSE_THRESHOLD_EQ
    thermal_threshold: float = settings.THERMAL_THAW_THRESHOLD_CELSIUS

    # Simulation scenario selection
    active_scenario: str = ScenarioPreset.LAKE_BURST.value
    
    # Dynamic time-series buffer for Reflex charts (max 15 records)
    history: list[dict] = [] #NOQA

    # Alert status
    alert_level: str = AlertLevel.GREEN.value
    alert_message: str = "System Initialised. Awaiting live stream..."
    action_required: str = "Standby."
    last_updated: str = "--:--:--"


    @rx.event
    def toggle_monitoring(self):
        """Start or stop the async sensor telemetry monitoring loop."""

        self.is_monitoring = not self.is_monitoring
        if self.is_monitoring:
            return DashboardState.run_sensor_stream


    @rx.event
    def set_surge_threshold(self, val: str) -> None:
        """Update surge rise threshold from UI input."""

        try:
            self.surge_threshold = float(val)
        except ValueError:
            pass


    @rx.event
    def set_seismic_threshold(self, val: str) -> None:
        """Update seismic magnitude threshold from UI input."""

        try:
            self.seismic_threshold = float(val)
        except ValueError:
            pass


    @rx.event
    def set_thermal_threshold(self, val: str) -> None:
        """Update thermal thaw threshold from UI input."""

        try:
            self.thermal_threshold = float(val)
        except ValueError:
            pass


    @rx.event
    def set_scenario(self, scenario_name: str) -> None:
        """Update active simulation scenario preset."""

        self.active_scenario = scenario_name


    @rx.event
    def export_csv(self):
        """
        Generates a CSV file from the current history buffer 
        and triggers browser download
        """

        if not self.history:
            return rx.toast.warning(
                "No telemetry history available to export.", position="top-right"
            )

        output = io.StringIO()
        writer = csv.writer(output)

        # Explanatory Metadata Header Block
        writer.writerow(["# GLACIER WATCHER - TELEMETRY DATA EXPORT"])
        writer.writerow([f"# Location ID: {self.location_id}"])
        writer.writerow([f"# Exported At (UTC): {datetime.now(UTC).strftime('%Y-%m-%d %H:%M:%S UTC')}"])
        writer.writerow([f"# Baseline River Depth: {settings.BASELINE_RIVER_DEPTH_METRES} m"])
        writer.writerow(["# ACTIVE RISK THRESHOLDS:"])
        writer.writerow([f"#   - Surge Rise Warning Delta: +{self.surge_threshold} m above baseline"])
        writer.writerow([f"#   - Seismic Collapse Trigger: M{self.seismic_threshold} EQ"])
        writer.writerow([f"#   - Thermal Thaw Marker: {self.thermal_threshold} deg C"])
        writer.writerow(["# DATA COLUMNS: Timestamp (UTC), River Depth (metres), Seismic Force (EQ Magnitude), Surface Temp (Celsius)"])
        writer.writerow([])  # Blank spacer row

        # Write CSV header
        writer.writerow([
            "Timestamp", 
            "River Depth (m)",
            "Seismic Magnitude (EQ)",
            "Surface Temp (deg C)",
        ])

        # Write buffer rows
        for record in self.history:
            writer.writerow([
                record.get("time", ""),
                record.get("depth", ""),
                record.get("seismic", ""),
                record.get("temp", ""),
            ])

        return rx.download(
            data=output.getvalue(),
            filename=f"glacier_telemetry_{self.location_id.lower()}.csv",
        )


    @rx.event(background=True)
    async def run_sensor_stream(self):
        """
        Background worker updating metrics, 
        historic buffers, and triggering UI toasts & alerts.
        """

        engine = WarningEngine()
        notifier = NotificationDispatcher()

        # Track last dispatched alert level locally to prevent UI toast spam
        last_toast_level: AlertLevel | None = None

        # Safely extract scenario string from Reflex state context
        async with self:
            selected_scenario = self.active_scenario

        # Resolve enum preset in outer function scope so variable is assigned
        preset = next(
            (p for p in ScenarioPreset if p.value == selected_scenario),
            ScenarioPreset.LAKE_BURST,
        )

        async for readout in generate_simulated_stream(scenario=preset):
            async with self:
                if not self.is_monitoring:
                    break

                alert = engine.evaluate(
                    readout,
                    surge_threshold=self.surge_threshold,
                    seismic_threshold=self.seismic_threshold,
                    thermal_threshold=self.thermal_threshold,
                )
                timestamp_str = datetime.fromtimestamp(
                    readout.timestamp, tz=UTC
                ).strftime("%H:%M:%S")

                # Update state metrics
                self.surface_temp = readout.surface_temp_celsius
                self.seismic_mag = readout.seismic_magnitude_eq
                self.river_depth = readout.river_depth_metres

                self.alert_level = alert.level.value
                self.alert_message = alert.message
                self.action_required = alert.action_required
                self.last_updated = timestamp_str

                # Push data point to historic buffer for live rendering
                new_point = {
                    "time": timestamp_str,
                    "depth": readout.river_depth_metres,
                    "seismic": readout.seismic_magnitude_eq,
                    "temp": readout.surface_temp_celsius,
                }

                # Keep fixed rolling window of 15 points
                updated_history = self.history + [new_point]
                if len(updated_history) > 15:
                    updated_history = updated_history[-15:]
                self.history = updated_history

                # Trigger outbound webhook dispatch (if configured)
                await notifier.dispatch_if_critical(alert)

                # Trigger UI Toast and Audio Alarm on critical threat escalation (RED or ORANGE)
                if alert.level in (AlertLevel.RED, AlertLevel.ORANGE) and alert.level != last_toast_level:
                    last_toast_level = alert.level

                    if alert.level == AlertLevel.RED:
                        yield rx.call_script(
                            # Javascript
                            "const a = document.getElementById('red-alert-chime'); if (a) { a.currentTime = 0; a.play().catch(console.error); }"
                        )

                    yield rx.toast.error(
                        f"[{alert.level.value}] {alert.action_required}",
                        position="top-right",
                        duration=6000,
                    )
                elif alert.level not in (AlertLevel.RED, AlertLevel.ORANGE):
                    # Reset tracker when returning to safe levels
                    last_toast_level = alert.level

            await asyncio.sleep(settings.SIMULATION_TICK_INTERVAL_SEC)


    @rx.event
    def set_station(self, station_name: str) -> None:
        """Update active monitoring station."""

        self.selected_station = station_name

        for station_id, display_name in settings.MONITORING_STATIONS.items():
            if display_name == station_name:
                self.location_id = station_id
                break