"""Reflex Configuration File for Glacier Watcher."""

import reflex as rx
from reflex_base.plugins.sitemap import SitemapPlugin
from reflex_components_radix.plugin import RadixThemesPlugin

config = rx.Config(
    app_name="glacier_watcher",
    frontend_port=3000,
    backend_port=8000,
    cors_allowed_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    
    plugins=[
        RadixThemesPlugin(),
        SitemapPlugin(),
    ],
)