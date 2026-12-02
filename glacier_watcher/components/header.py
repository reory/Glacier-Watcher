"""Top header controls component."""

import reflex as rx

from glacier_watcher.state import DashboardState


def header_controls() -> rx.Component:
    """Top header layout with title, export button, theme toggle, and stream toggle."""

    return rx.hstack(
        # Title block
        rx.vstack(
            rx.heading("GLACIER WATCHER", size="9"),
            rx.text(
                DashboardState.selected_station, 
                color_scheme="blue",
                weight="medium",
            ),
            rx.text(
                "Real-time Telemetry & Risk Visualizer",
                color_scheme="gray",
            ),
            align="start",
        ),
        # Globe icon centred in the top header gap
        rx.center(
            rx.icon(tag="globe", size=36, color=rx.color("blue", 9)),
            padding_x="4",
        ),
        # Right-side action controls
        rx.hstack(
            rx.button(
                "Export Telemetry",
                on_click=DashboardState.export_csv,
                variant="soft",
                color_scheme="blue",
                size="3",
            ),
            rx.color_mode.button(),
            rx.button(
                rx.cond(
                    DashboardState.is_monitoring,
                    "Stop Stream",
                    "Start Live Stream",
                ),
                on_click=DashboardState.toggle_monitoring,
                color_scheme=rx.cond(
                    DashboardState.is_monitoring, "red", "blue"
                ),
                size="3",
            ),
            spacing="3",
            align="center",
        ),
        justify="between",
        align="center",
        width="100%",
        padding_y="4",
    )