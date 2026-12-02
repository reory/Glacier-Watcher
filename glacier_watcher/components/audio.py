"""HTML5 Audio Alarm component for critical alert escalation."""

import reflex as rx


def audio_alarm() -> rx.Component:
    """Renders a hidden HTML5 audio player for emergency chime alerts."""

    return rx.el.audio(
        rx.el.source(
            src="https://assets.mixkit.co/active_storage/sfx/951/951-preview.mp3",
            type="audio/mpeg",
        ),
        id="red-alert-chime",
        preload="auto",
        style={"display": "none"},
    )