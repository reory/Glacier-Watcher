"""Threshold control components for the Glacier Watcher dashboard."""

import reflex as rx
from reflex import event

from glacier_watcher.state import DashboardState


def scenario_selector() -> rx.Component:
    """Renders preset scenario trigger buttons to test disaster simulation pathways."""

    return rx.vstack(
        rx.text("Simulation Scenario Presets", size="2", weight="medium"),
        rx.hstack(
            rx.button(
                "Nominal Baseline",
                on_click=DashboardState.set_scenario("Nominal Baseline"),
                variant=rx.cond(
                    DashboardState.active_scenario == "Nominal Baseline",
                    "solid",
                    "outline",
                ),
                color_scheme="green",
                size="2",
            ),
            rx.button(
                "Thermal Thaw",
                on_click=DashboardState.set_scenario("Accelerated Thaw"),
                variant=rx.cond(
                    DashboardState.active_scenario == "Accelerated Thaw",
                    "solid",
                    "outline",
                ),
                color_scheme="yellow",
                size="2",
            ),
            rx.button(
                "Seismic Collapse",
                on_click=DashboardState.set_scenario("Seismic Detachment"),
                variant=rx.cond(
                    DashboardState.active_scenario == "Seismic Detachment",
                    "solid",
                    "outline",
                ),
                color_scheme="orange",
                size="2",            
            ),
            rx.button(
                "Lake Burst Surge",
                on_click=DashboardState.set_scenario("Downstream Lake Burst"),
                variant=rx.cond(
                    DashboardState.active_scenario == "Downstream Lake Burst",
                    "solid",
                    "outline",
                ),
                color_scheme="red",
                size="2",
            ),
            spacing="3",
            wrap="wrap",
        ),
        align="start",
        spacing="2",
        width="100%",
    )


def threshold_control(
    label: str,
    value: float | rx.Var[float],
    on_change: event.EventCallback[str],
    unit: str,
) -> rx.Component:
    """Reusable input component for dynamic warning threshold tweaking."""

    return rx.vstack(
        rx.text(label, size="2", weight="medium"),
        rx.hstack(
            rx.input(
                value=value,
                on_change=on_change,
                type="number",
                width="120px",
            ),
            rx.text(unit, size="2", color_scheme="blue"),
            align="center",
            spacing="2",
        ),
        align="start",
        spacing="1",
    )


def threshold_panel() -> rx.Component:
    """Dynamic Hazard Threshold Calibration panel."""

    return rx.card(
        rx.vstack(
            rx.heading("⚙️ Dynamic Hazard Threshold Calibration", size="3"),
            station_selector(),
            rx.divider(),
            scenario_selector(),
            rx.divider(),
            rx.grid(
                threshold_control(
                    "Surge Warning Delta",
                    DashboardState.surge_threshold,
                    DashboardState.set_surge_threshold,
                    "m above baseline",
                ),
                threshold_control(
                    "Seismic Collapse Trigger",
                    DashboardState.seismic_threshold,
                    DashboardState.set_seismic_threshold,
                    "EQ Magnitude",
                ),
                threshold_control(
                    "Thermal Thaw Marker",
                    DashboardState.thermal_threshold,
                    DashboardState.set_thermal_threshold,
                    "°C Moving Avg",
                ),
                columns="3",
                spacing="4",
                width="100%",
            ),
            align="start",
            spacing="3",
        ),
        size="2",
        width="100%",
    )


def station_selector() -> rx.Component:
    """Monitoring station selector."""

    return rx.vstack(
        rx.text(
            "Monitoring Station",
            size="2",
            weight="medium",
        ),
        rx.select(
            DashboardState.station_options,
            value=DashboardState.selected_station,
            on_change=DashboardState.set_station,
            width="320px",
        ),
        align="start",
        spacing="2",
    )