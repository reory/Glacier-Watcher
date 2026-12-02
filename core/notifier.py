"""Outbound notification dispatcher for critical Glacier Watcher alerts."""

import asyncio
import json
import logging
import urllib.error
import urllib.request

from models.telemetry import AlertEvent, AlertLevel

logger = logging.getLogger("glacier_watcher")


class NotificationDispatcher:
    """Handles rate-limited emergency alert dispatches."""

    def __init__(self, webhook_url: str | None = None) -> None:
        self.webhook_url = webhook_url
        self.last_dispatched_level: AlertLevel = AlertLevel.GREEN


    async def dispatch_if_critical(self, event: AlertEvent) -> None:
        """Dispatch external alert if level escalates to ORANGE or RED."""
        
        if event.level in (AlertLevel.RED, AlertLevel.ORANGE):
            if event.level != self.last_dispatched_level:
                self.last_dispatched_level = event.level
                await self._send_webhook(event)
        else:
            self.last_dispatched_level = event.level


    def _execute_post_request(self, payload: dict) -> int:
        """
        Synchronous HTTP worker executed off 
        the asyncio event loop in a separate thread.
        """

        assert self.webhook_url is not None

        req = urllib.request.Request(
            self.webhook_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.status


    async def _send_webhook(self, event: AlertEvent) -> None:
        """Send non-blocking HTTP webhook payload to emergency gateway/Discord/Slack."""

        payload = {
            "content": f"🚨 **GLACIER WATCHER ALERT [{event.level.value}]** 🚨",
            "embeds": [
                {
                    "title": f"Critical Event - Location: {event.location_id}",
                    "description": event.message,
                    "color": 15158332 if event.level == AlertLevel.RED else 15105570,
                    "fields": [
                        {"name": "Action Required", "value": event.action_required}
                    ],
                }
            ],
        }

        logger.warning("DISPATCHING OUTBOUND EMERGENCY ALERT: %s", event.message)

        if not self.webhook_url:
            return  # Operating in simulation/log-only mode

        try:
            # Offload blocking HTTP call to a separate worker thread (Fixes ASYNC210)
            status = await asyncio.to_thread(self._execute_post_request, payload)
            logger.info("Webhook dispatched successfully: HTTP %s", status)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as err:
            # Catch specific network exceptions
            logger.error("Failed to send emergency webhook: %s", err)