"""Reflex Web App Entry Point."""

import reflex as rx

from glacier_watcher.components.audio import audio_alarm
from glacier_watcher.components.banner import status_banner
from glacier_watcher.components.charts import telemetry_charts
from glacier_watcher.components.controls import threshold_panel
from glacier_watcher.components.header import header_controls
from glacier_watcher.components.metrics import metric_card
from glacier_watcher.state import DashboardState


def index() -> rx.Component:
    """Main dashboard visual view aggregating modular UI components."""

    return rx.container(
        rx.vstack(
            audio_alarm(),
            header_controls(),
            rx.divider(),
            threshold_panel(),
            # Metrics Grid
            rx.grid(
                metric_card("Surface Temp", f"{DashboardState.surface_temp:.1f}", "°C"),
                metric_card("Seismic Force", f"M{DashboardState.seismic_mag:.1f}", "EQ"),
                metric_card("River Water Level", f"{DashboardState.river_depth:.2f}", "m"),
                columns="3",
                spacing="4",
                width="100%",
            ),
            status_banner(),
            telemetry_charts(),
            spacing="5",
            width="100%",
        ),
        max_width="1000px",
        padding="6",
    )


app = rx.App()
app.add_page(index, title="Glacier Watcher | Visual Dashboard")