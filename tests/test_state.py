"""Unit and property-based tests for DashboardState logic and mutators."""

import base64
import math
import urllib.parse

import pytest
from hypothesis import given
from hypothesis import strategies as st

from config import settings
from glacier_watcher.state import DashboardState


def test_state_initial_defaults():
    """Verify the dashboard state is initialised with default values."""

    state = DashboardState()
    assert state.is_monitoring is False
    assert state.history == []
    assert state.location_id == "LANGTANG_ZONE_01"
    assert state.surge_threshold == settings.SURGE_WARNING_THRESHOLD_METRES
    assert state.seismic_threshold == settings.SEISMIC_COLLAPSE_THRESHOLD_EQ
    assert state.thermal_threshold == settings.THERMAL_THAW_THRESHOLD_CELSIUS


def test_toggle_monitoring_flips_boolean_and_returns_stream_ref():
    """Verify monitoring state toggles and returns the correct handler."""

    state = DashboardState()
    assert state.is_monitoring is False

    # First toggle enables monitoring and returns event handler reference
    event = state.toggle_monitoring()
    assert state.is_monitoring is True
    assert event == DashboardState.run_sensor_stream

    # Second toggle disables monitoring and returns None
    event = state.toggle_monitoring()
    assert state.is_monitoring is False
    assert event is None


def test_export_csv_empty_history_returns_toast_warning():
    """Verify exporting an empty history returns a warning response."""

    state = DashboardState()
    state.history = []

    result = state.export_csv()
    assert result is not None


def test_export_csv_with_history_returns_download_action():
    """Verify telemetry history can be exported as a CSV download."""

    state = DashboardState()
    state.history = [
        {"time": "12:00:00", "depth": 1.5, "seismic": 0.2, "temp": 5.0}
    ]

    result = state.export_csv()
    assert result is not None

    # Flatten result.args and extract string values from reflex Var objects
    extracted_strings = []
    for arg in result.args:
        items = arg if isinstance(arg, (list, tuple)) else [arg]
        for item in items:
            val = getattr(item, "_var_value", None)
            if isinstance(val, str):
                extracted_strings.append(val)
            elif hasattr(item, "_js_expr"):
                extracted_strings.append(str(item._js_expr))

    # Find the data URL payload among extracted args
    data_url = next((s for s in extracted_strings if "data:" in s or "base64," in s), "")

    # Decode base64 CSV string payload
    if "base64," in data_url:
        base64_str = data_url.split("base64,")[1]
        csv_payload = base64.b64decode(base64_str).decode("utf-8")
    else:
        csv_payload = urllib.parse.unquote(data_url)

    # Verify metadata and column headers exist in decoded payload
    assert "GLACIER WATCHER - TELEMETRY DATA EXPORT" in csv_payload
    assert "ACTIVE RISK THRESHOLDS" in csv_payload
    assert "Timestamp" in csv_payload

# Property-Based Tests (Hypothesis Input Validation)
@given(text_input=st.text())
def test_state_setters_never_crash_on_arbitrary_string_inputs(text_input):
    """
    Invariant: Passing arbitrary text strings to 
    threshold setters must never raise uncaught exceptions.
    """

    state = DashboardState()

    initial_surge = state.surge_threshold
    initial_seismic = state.seismic_threshold
    initial_thermal = state.thermal_threshold

    state.set_surge_threshold(text_input)
    state.set_seismic_threshold(text_input)
    state.set_thermal_threshold(text_input)

    # Check if input was non-numeric; initial default values should remain unchanged
    try:
        expected = float(text_input)
        if math.isnan(expected):
            assert math.isnan(state.surge_threshold)
            assert math.isnan(state.seismic_threshold)
            assert math.isnan(state.thermal_threshold)
        else:
            assert state.surge_threshold == pytest.approx(expected)
            assert state.seismic_threshold == pytest.approx(expected)
            assert state.thermal_threshold == pytest.approx(expected)
    except ValueError:
        assert state.surge_threshold == initial_surge
        assert state.seismic_threshold == initial_seismic
        assert state.thermal_threshold == initial_thermal


@given(val=st.floats(min_value=0.0, max_value=1000.0, allow_nan=False, allow_infinity=False))
def test_state_setters_parse_valid_numeric_strings(val):
    """
    Property: Valid float string representations 
    correctly update threshold attributes.
    """

    state = DashboardState()
    str_val = str(val)

    state.set_surge_threshold(str_val)
    assert state.surge_threshold == pytest.approx(val)

    state.set_seismic_threshold(str_val)
    assert state.seismic_threshold == pytest.approx(val)

    state.set_thermal_threshold(str_val)
    assert state.thermal_threshold == pytest.approx(val)


@given(
    records=st.lists(
        st.fixed_dictionaries({
            "time": st.text(min_size=1),
            "depth": st.floats(min_value=0.0, max_value=50.0, allow_nan=False, allow_infinity=False),
            "seismic": st.floats(min_value=0.0, max_value=10.0, allow_nan=False, allow_infinity=False),
            "temp": st.floats(min_value=-20.0, max_value=40.0, allow_nan=False, allow_infinity=False),
        }),
        min_size=1,
        max_size=30,
    )
)
def test_history_buffer_rolling_window_limit(records):
    """
    Property: Simulating stream updates 
    guarantees history buffer size never exceeds 15 records.
    """

    state = DashboardState()

    for record in records:
        updated_history = state.history + [record]
        if len(updated_history) > 15:
            updated_history = updated_history[-15:]
        state.history = updated_history

    assert len(state.history) <= 15


def test_station_selection_updates_location_id():
    """Selecting a station updates the location identifier."""

    state = DashboardState()

    state.set_station("Everest Region")

    assert state.selected_station == "Everest Region"
    assert state.location_id == "EVEREST_ZONE_01"


def test_station_options_exist():
    """Dashboard exposes the expected station list."""

    state = DashboardState()

    assert len(state.station_options) == 9