"""Unit tests for NotificationDispatcher handling rate-limiting and webhook delivery."""

import asyncio
import time
from unittest.mock import patch

import pytest

from core.notifier import NotificationDispatcher
from models.telemetry import AlertEvent, AlertLevel


@pytest.fixture
def sample_alert_red():
    """Provide a sample red alert event."""

    return AlertEvent(
        timestamp=int(time.time()),
        level=AlertLevel.RED,
        location_id="LANGTANG_ZONE_01",
        message="Immediate River Surge In Progress",
        action_required="EVACUATE LOW-LYING AREAS IMMEDIATELY",
    )


@pytest.fixture
def sample_alert_orange():
    """Provide a sample orange alert event."""

    return AlertEvent(
        timestamp=int(time.time()),
        level=AlertLevel.ORANGE,
        location_id="LANGTANG_ZONE_01",
        message="Seismic Detachment Detected",
        action_required="Prepare local response teams",
    )


@pytest.fixture
def sample_alert_green():
    """Provide a sample green alert event."""

    return AlertEvent(
        timestamp=int(time.time()),
        level=AlertLevel.GREEN,
        location_id="LANGTANG_ZONE_01",
        message="System Normal",
        action_required="Standby",
    )


def test_no_webhook_sent_for_green_or_yellow_alerts(sample_alert_green):
    """Verify non-critical alerts do not trigger webhook dispatch."""

    dispatcher = NotificationDispatcher(webhook_url="https://hooks.example.com/alert")

    with patch.object(dispatcher, "_send_webhook") as mock_send:
        asyncio.run(dispatcher.dispatch_if_critical(sample_alert_green))
        mock_send.assert_not_called()
        assert dispatcher.last_dispatched_level == AlertLevel.GREEN


def test_critical_alert_triggers_webhook_dispatch(sample_alert_red):
    """Verify critical alerts trigger webhook dispatch."""

    dispatcher = NotificationDispatcher(webhook_url="https://hooks.example.com/alert")

    with patch.object(dispatcher, "_send_webhook") as mock_send:
        asyncio.run(dispatcher.dispatch_if_critical(sample_alert_red))
        mock_send.assert_called_once_with(sample_alert_red)
        assert dispatcher.last_dispatched_level == AlertLevel.RED


def test_rate_limiting_deduplicates_consecutive_same_level_alerts(sample_alert_red):
    """Verify duplicate alert levels are not dispatched repeatedly."""

    dispatcher = NotificationDispatcher(webhook_url="https://hooks.example.com/alert")

    with patch.object(dispatcher, "_send_webhook") as mock_send:
        # First dispatch triggers webhook call
        asyncio.run(dispatcher.dispatch_if_critical(sample_alert_red))
        assert mock_send.call_count == 1

        # Consecutive dispatch at same level is suppressed
        asyncio.run(dispatcher.dispatch_if_critical(sample_alert_red))
        assert mock_send.call_count == 1


def test_log_only_mode_when_webhook_url_is_none(sample_alert_red):
    """Verify log-only mode skips webhook requests."""

    dispatcher = NotificationDispatcher(webhook_url=None)

    with patch.object(dispatcher, "_execute_post_request") as mock_exec:
        asyncio.run(dispatcher.dispatch_if_critical(sample_alert_red))
        # Should exit early in log-only mode without executing HTTP request
        mock_exec.assert_not_called()


def test_webhook_handles_network_error_gracefully(sample_alert_red):
    """Verify webhook failures are handled without raising exceptions."""

    dispatcher = NotificationDispatcher(webhook_url="https://hooks.example.com/alert")

    with patch.object(
        dispatcher,
        "_execute_post_request",
        side_effect=TimeoutError("Connection timed out"),
    ):
        # Should log error internally without raising an unhandled exception
        asyncio.run(dispatcher.dispatch_if_critical(sample_alert_red))