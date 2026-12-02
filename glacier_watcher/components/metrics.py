"""Metric card UI components."""

import reflex as rx


def metric_card(title: str, value: str, unit: str) -> rx.Component:
    """Reusable metric card component."""

    return rx.card(
        rx.vstack(
            rx.text(title, size="2", color_scheme="gray"),
            rx.heading(f"{value} {unit}", size="6"),
            align="start",
            spacing="1",
        ),
        size="2",
        width="100%",
    )