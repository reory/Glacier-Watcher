"""
Property-based and unit tests for core warning 
evaluation engine using pytest and hypothesis.
"""

import time

import pytest
from hypothesis import given
from hypothesis import strategies as st

from config import settings
from core.engine import WarningEngine
from models.telemetry import AlertEvent, AlertLevel, TelemetryReadout


@pytest.fixture
def engine():
    """Return a warning engine for testing."""

    return WarningEngine()


def create_readout(depth=None, seismic=0.5, temp=2.0):
    """Helper fixture to build sample telemetry readouts defaulting to baseline depth."""

    if depth is None:
        depth = settings.BASELINE_RIVER_DEPTH_METRES

    return TelemetryReadout(
        timestamp=int(time.time()),
        location_id="TEST_STATION_01",
        river_depth_metres=depth,
        seismic_magnitude_eq=seismic,
        surface_temp_celsius=temp,
    )


# ---------------------------------------------------------------------------
# Unit Tests (Deterministic Scenarios)
# ---------------------------------------------------------------------------

def test_nominal_telemetry_returns_green(engine):
    """Verify nominal telemetry produces a green alert."""

    readout = create_readout(
        depth=settings.BASELINE_RIVER_DEPTH_METRES, 
        seismic=1.0, 
        temp=5.0
    )
    event = engine.evaluate(readout)
    assert event.level == AlertLevel.GREEN


def test_dynamic_surge_threshold_triggers_red(engine):
    """Verify surge conditions trigger a red alert."""

    # Calculate depth explicitly above baseline to guarantee surge_delta >= surge_threshold
    surge_threshold = 2.0
    depth_with_surge = settings.BASELINE_RIVER_DEPTH_METRES + surge_threshold + 0.5

    readout = create_readout(depth=depth_with_surge)
    event = engine.evaluate(readout, surge_threshold=surge_threshold)

    assert event.level == AlertLevel.RED
    assert "Surge detected" in event.message


def test_seismic_threshold_triggers_orange(engine):
    """Verify seismic activity triggers an orange alert."""

    readout = create_readout(seismic=5.0)
    event = engine.evaluate(readout, seismic_threshold=4.8)
    assert event.level == AlertLevel.ORANGE


# ---------------------------------------------------------------------------
# Property-Based Tests (Hypothesis Generated Inputs)
# ---------------------------------------------------------------------------

@given(
    depth=st.floats(
        min_value=-10.0, max_value=100.0, allow_nan=False, allow_infinity=False),
    seismic=st.floats(
        min_value=0.0, max_value=10.0, allow_nan=False, allow_infinity=False),
    temp=st.floats(
        min_value=-50.0, max_value=60.0, allow_nan=False, allow_infinity=False),
    surge_thresh=st.floats(
        min_value=0.1, max_value=20.0, allow_nan=False, allow_infinity=False),
)
def test_engine_always_returns_valid_alert_event(depth, seismic, temp, surge_thresh):
    """
    Invariant: engine.evaluate must always 
    return a valid AlertEvent without raising unexpected errors.
    """

    eng = WarningEngine()
    readout = TelemetryReadout(
        timestamp=1700000000,
        location_id="HYPOTHESIS_STATION",
        river_depth_metres=depth,
        seismic_magnitude_eq=seismic,
        surface_temp_celsius=temp,
    )

    event = eng.evaluate(readout, surge_threshold=surge_thresh)

    assert isinstance(event, AlertEvent)
    assert isinstance(event.level, AlertLevel)
    assert isinstance(event.message, str)
    assert isinstance(event.action_required, str)


@given(threshold=st.floats(
    min_value=0.1, max_value=10.0, allow_nan=False, allow_infinity=False),
    surge_offset=st.floats(min_value=0.01, max_value=50.0, allow_nan=False,
    allow_infinity=False),
)
def test_surge_threshold_property(threshold, surge_offset):
    """
    Property: Any river depth exceeding 
    baseline + threshold MUST trigger AlertLevel.RED.
    """

    eng = WarningEngine()
    
    # Explicitly calculate river depth to guarantee surge_delta >= threshold
    target_surge_delta = threshold + surge_offset
    river_depth = settings.BASELINE_RIVER_DEPTH_METRES + target_surge_delta

    readout = TelemetryReadout(
        timestamp=1700000000,
        location_id="HYPOTHESIS_STATION",
        river_depth_metres=river_depth,
        seismic_magnitude_eq=0.0,
        surface_temp_celsius=0.0,
    )

    event = eng.evaluate(
        readout, 
        surge_threshold=threshold,
        seismic_threshold=10.0,
        thermal_threshold=100.0,
    )
    
    assert event.level == AlertLevel.RED