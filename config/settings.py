"""Configuration constants and warning threshold settings for Glacier Watcher."""

# Baseline thresholds derived from August 2026 Langtang Lirung / Lhende Khola data
BASELINE_RIVER_DEPTH_METRES: float = 2.0
SURGE_WARNING_THRESHOLD_METRES: float = 4.0  # +4m rise triggers RED alert

SEISMIC_COLLAPSE_THRESHOLD_EQ: float = 4.8   # M4.8+ force impact from rock/ice fall
THERMAL_THAW_THRESHOLD_CELSIUS: float = 12.0  # Prolonged heatwave marker

TELEMETRY_WINDOW_SIZE: int = 10               # Moving window for temp analysis
SIMULATION_TICK_INTERVAL_SEC: float = 1.0     # Async loop tick rate

# Monitoring Stations
MONITORING_STATIONS: dict[str, str] = {
    "LANGTANG_ZONE_01": "Langtang Valley",
    "EVEREST_ZONE_01": "Everest Region",
    "ANNAPURNA_ZONE_01": "Annapurna Range",
    "MANASLU_ZONE_01": "Manaslu Region",
    "DHAULAGIRI_ZONE_01": "Dhaulagiri Massif",
    "KANCHENJUNGA_ZONE_01": "Kanchenjunga Region",
    "MAKALU_ZONE_01": "Makalu Glacier Basin",
    "ROLWALING_ZONE_01": "Rolwaling Valley",
    "MUSTANG_ZONE_01": "Upper Mustang Basin",
}