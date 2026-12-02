"""Time-series chart components using Recharts."""

import reflex as rx

from glacier_watcher.state import DashboardState


def telemetry_charts() -> rx.Component:
    """Reactive Real-Time Graphs (River Surge Area Chart & Seismic Line Chart)."""

    # Reactive Real-Time Graphs (Recharts)
    return rx.grid(
        # Chart 1: River Depth Surge Area Chart
        rx.card(
            rx.vstack(
                rx.heading("Downstream River Surge (Metres)", size="3"),
                rx.recharts.area_chart(
                    rx.recharts.area(
                        data_key="depth",
                        stroke=rx.color_mode_cond(
                            light="#2563eb",
                            dark="#60a5fa",
                        ),
                        fill=rx.color_mode_cond(
                            light="#bfdbfe",
                            dark="#1e3a8a",
                        ),
                    ),
                    rx.recharts.x_axis(data_key="time"),
                    rx.recharts.y_axis(),
                    rx.recharts.graphing_tooltip(),
                    data=DashboardState.history,
                    height=250,
                    width="100%",
                ),
                align="start",
                width="100%",
            ),
            width="100%",
        ),
        # Chart 2: Seismic Detachment Impact Line Chart
        rx.card(
            rx.vstack(
                rx.heading("Kinetic Seismic Magnitude (EQ)", size="3"),
                rx.recharts.line_chart(
                    rx.recharts.line(
                        data_key="seismic",
                        stroke=rx.color_mode_cond(
                            light="#dc2626",
                            dark="#f87171",
                        ),
                        stroke_width=2,
                    ),
                    rx.recharts.x_axis(data_key="time"),
                    rx.recharts.y_axis(),
                    rx.recharts.graphing_tooltip(),
                    data=DashboardState.history,
                    height=250,
                    width="100%",
                ),
                align="start",
                width="100%",
            ),
            width="100%",
        ),
        columns="2",
        spacing="4",
        width="100%",
    )