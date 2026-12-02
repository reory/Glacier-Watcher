"""Unit tests for telemetry simulator stream generation across scenario presets."""

import asyncio

import pytest

from core.simulator import ScenarioPreset, generate_simulated_stream
from models.telemetry import TelemetryReadout


def _collect_stream(
    scenario: ScenarioPreset = ScenarioPreset.LAKE_BURST,
    location_id: str = "LANGTANG_ZONE_01",
)-> list[TelemetryReadout]:
    """Consume the async generator stream into a list for a given scenario."""

    async def _runner():
        """Gather telemetry events for test assertions."""

        readouts = []
        async for readout in generate_simulated_stream(
            scenario=scenario,
            location_id=location_id,
        ):
            readouts.append(readout)
        return readouts

    return asyncio.run(_runner())


def test_stream_yields_expected_number_of_scenarios():
    """Verify stream yields the complete set of scenario readouts."""

    readouts = _collect_stream()
    assert len(readouts) >= 1


def test_stream_yields_valid_telemetry_readouts():
    """Verify stream yields valid TelemetryReadout instances with correct types."""

    readouts = _collect_stream()
    for readout in readouts:
        assert isinstance(readout, TelemetryReadout)
        assert isinstance(readout.timestamp, (int, float))
        assert isinstance(readout.surface_temp_celsius, float)
        assert isinstance(readout.seismic_magnitude_eq, float)
        assert isinstance(readout.river_depth_metres, float)


def test_stream_propagates_location_id():
    """Verify selected location is preserved in all telemetry readouts."""

    location_id = "EVEREST_ZONE_01"

    readouts = _collect_stream(location_id=location_id)

    assert len(readouts) > 0

    for readout in readouts:
        assert readout.location_id == location_id


def test_stream_timestamps_are_strictly_monotonically_increasing():
    """Verify stream timestamps increase sequentially across time steps."""

    readouts = _collect_stream()
    timestamps = [r.timestamp for r in readouts]

    for i in range(1, len(timestamps)):
        assert timestamps[i] > timestamps[i - 1]


def test_stream_simulates_surge_event():
    """
    Verify simulator default scenario generates 
    seismic collapse and river surge milestones.
    """

    readouts = _collect_stream(ScenarioPreset.LAKE_BURST)

    # Peak seismic event (Index 2: M5.2 collapse)
    assert readouts[2].seismic_magnitude_eq == pytest.approx(5.2)

    # Downstream surge event (Index 3: 7.8m depth)
    assert readouts[3].river_depth_metres == pytest.approx(7.8)


@pytest.mark.parametrize(
    ("scenario", "expected_min_length", "expected_max_temp", 
    "expected_max_seismic", "expected_max_depth"
    ),
    [
        (ScenarioPreset.BASELINE, 1, 3.5, 0.1, 2.1),
        (ScenarioPreset.THERMAL_THAW, 4, 16.5, 0.5, 2.6),
        (ScenarioPreset.SEISMIC_COLLAPSE, 4, 4.0, 5.8, 2.8),
        (ScenarioPreset.LAKE_BURST, 4, 14.5, 5.2, 7.8),
    ],
)
def test_scenario_presets_yield_distinct_telemetry_profiles(
    scenario: ScenarioPreset,
    expected_min_length: int,
    expected_max_temp: float,
    expected_max_seismic: float,
    expected_max_depth: float,
):
    """Verify each ScenarioPreset emits telemetry matching production simulator bounds."""

    readouts = _collect_stream(scenario)
    assert len(readouts) >= expected_min_length

    max_temp = max(r.surface_temp_celsius for r in readouts)
    max_seismic = max(r.seismic_magnitude_eq for r in readouts)
    max_depth = max(r.river_depth_metres for r in readouts)

    assert max_temp == pytest.approx(expected_max_temp)
    assert max_seismic == pytest.approx(expected_max_seismic)
    assert max_depth == pytest.approx(expected_max_depth)