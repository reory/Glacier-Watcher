"""Status callout banner component."""

from typing import Literal

import reflex as rx

from glacier_watcher.state import DashboardState
from models.telemetry import AlertLevel


def alert_badge_colour(
    level: str | rx.Var[str],
) -> rx.Var[Literal["red", "orange", "yellow", "green"]]:
    """Map alert level string to badge status colors."""

    return rx.cond(
        level == AlertLevel.RED.value,
        "red",
        rx.cond(
            level == AlertLevel.ORANGE.value,
            "orange",
            rx.cond(
                level == AlertLevel.YELLOW.value,
                "yellow",
                "green",
            ),
        ),
    )


def status_banner() -> rx.Component:
    """Callout banner displaying current alert status and actions."""

    return rx.card(
        rx.vstack(
            rx.hstack(
                rx.badge(
                    DashboardState.alert_level,
                    color_scheme=alert_badge_colour(DashboardState.alert_level),
                    size="3",
                ),
                rx.text(
                    f"Last Tick: {DashboardState.last_updated}",
                    size="2",
                    color_scheme="gray",
                ),
                justify="between",
                width="100%",
            ),
            rx.heading(DashboardState.alert_message, size="4"),
            rx.callout(
                DashboardState.action_required,
                icon="triangle_alert",
                color_scheme=alert_badge_colour(DashboardState.alert_level),
                width="100%",
            ),
            align="start",
            spacing="3",
        ),
        size="3",
        width="100%",
        margin_y="2",
    )