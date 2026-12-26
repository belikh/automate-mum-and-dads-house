"""Unit tests for the pure-Python hydraulic, wetting-front, leak, foundation, and IDW engine."""

from __future__ import annotations

from custom_components.jupiter_garden.engine import (
    estimate_moisture_field_idw,
    evaluate_foundation_stability,
    evaluate_hydraulic_safety,
    plan_hydraulic_batch,
)
from custom_components.jupiter_garden.models import ZoneLiveState, ZoneSpec


def test_knapsack_packs_within_32_lpm_and_queues_overflow(
    sample_zone_specs: list[ZoneSpec],
) -> None:
    specs = {s.zone_id: s for s in sample_zone_specs}
    zones = [
        ZoneLiveState(
            spec=specs["bed_1"],
            mesh_connected=True,
            top_75mm_vwc=19.0,
            bot_190mm_vwc=24.0,
        ),
        ZoneLiveState(
            spec=specs["lawn_1"],
            mesh_connected=True,
            top_75mm_vwc=18.0,
            bot_190mm_vwc=23.0,
        ),
        ZoneLiveState(
            spec=specs["lawn_2"],
            mesh_connected=True,
            top_75mm_vwc=17.5,
            bot_190mm_vwc=23.0,
        ),
        ZoneLiveState(
            spec=specs["foundation_north"],
            mesh_connected=True,
            top_75mm_vwc=24.0,
            bot_190mm_vwc=19.5,
        ),
    ]

    plan = plan_hydraulic_batch(
        zones,
        schedule_enabled=True,
        max_flow_lpm=32.0,
        max_concurrent_valves=5,
    )

    # Priority order: foundation_north (3 L/min, prio 95) + bed_1 (8 L/min, prio 70)
    # + lawn_1 (14 L/min, prio 60) = 25.0 L/min <= 32.0 L/min.
    # lawn_2 (13 L/min) would push flow to 38.0 L/min, so it must queue.
    assert plan.active_zone_ids == ("foundation_north", "bed_1", "lawn_1")
    assert plan.queued_zone_ids == ("lawn_2",)
    assert plan.zones_to_open == ("foundation_north", "bed_1", "lawn_1")
    assert plan.expected_flow_lpm == 25.0
    assert plan.master_valve_open is True


def test_wetting_front_cutoff_on_75mm_target_or_190mm_deep_rise(
    sample_zone_specs: list[ZoneSpec],
) -> None:
    specs = {s.zone_id: s for s in sample_zone_specs}
    zones = [
        # lawn_1 reached 30.2% >= 30.0% target at 75 mm -> shut off
        ZoneLiveState(
            spec=specs["lawn_1"],
            valve_is_on=True,
            mesh_connected=True,
            top_75mm_vwc=30.2,
            bot_190mm_vwc=24.0,
            start_bot_190mm_vwc=23.5,
            active_seconds=600.0,
        ),
        # bed_1 still 27.0% at 75 mm, but 190 mm rose +3.4% -> deep percolation cutoff
        ZoneLiveState(
            spec=specs["bed_1"],
            valve_is_on=True,
            mesh_connected=True,
            top_75mm_vwc=27.0,
            bot_190mm_vwc=27.4,
            start_bot_190mm_vwc=24.0,
            active_seconds=720.0,
        ),
        # lawn_2 was queued and thirsty -> should now open in freed flow budget
        ZoneLiveState(
            spec=specs["lawn_2"],
            valve_is_on=False,
            mesh_connected=True,
            top_75mm_vwc=18.0,
            bot_190mm_vwc=22.0,
        ),
    ]

    plan = plan_hydraulic_batch(zones, schedule_enabled=True, max_flow_lpm=32.0)

    assert set(plan.cutoff_zone_ids) == {"lawn_1", "bed_1"}
    assert set(plan.zones_to_close) == {"lawn_1", "bed_1"}
    assert plan.active_zone_ids == ("lawn_2",)
    assert plan.zones_to_open == ("lawn_2",)
    assert plan.expected_flow_lpm == 13.0


def test_mesh_disconnect_and_rain_inhibit_lockouts(
    sample_zone_specs: list[ZoneSpec],
) -> None:
    specs = {s.zone_id: s for s in sample_zone_specs}
    zones = [
        # Disconnected 802.11s node must never open and must close if running
        ZoneLiveState(
            spec=specs["lawn_1"],
            valve_is_on=True,
            mesh_connected=False,
            top_75mm_vwc=15.0,
            bot_190mm_vwc=20.0,
        ),
        # Rain inhibit blocks normal garden zone
        ZoneLiveState(
            spec=specs["bed_1"],
            valve_is_on=False,
            mesh_connected=True,
            top_75mm_vwc=16.0,
            bot_190mm_vwc=20.0,
        ),
        # Foundation clay guard under house eaves still runs during rain inhibit if desiccated
        ZoneLiveState(
            spec=specs["foundation_north"],
            valve_is_on=False,
            mesh_connected=True,
            top_75mm_vwc=20.0,
            bot_190mm_vwc=19.0,
        ),
    ]

    plan = plan_hydraulic_batch(
        zones,
        schedule_enabled=True,
        rain_inhibit=True,
        max_flow_lpm=32.0,
    )

    assert plan.zones_to_close == ("lawn_1",)
    assert plan.active_zone_ids == ("foundation_north",)


def test_hydraulic_safety_detects_inverted_subsurface_leak_and_flow_faults(
    sample_zone_specs: list[ZoneSpec],
) -> None:
    specs = {s.zone_id: s for s in sample_zone_specs}

    # Case 1: Idle zone has 190 mm = 41% while 75 mm = 23% (delta 18% >= 14%) -> buried pipe leak
    leak_zone = ZoneLiveState(
        spec=specs["lawn_1"],
        valve_is_on=False,
        top_75mm_vwc=23.0,
        bot_190mm_vwc=41.0,
    )
    report_leak = evaluate_hydraulic_safety(
        [leak_zone],
        master_valve_is_on=False,
        expected_flow_lpm=0.0,
        trunk_flow_lpm=0.0,
        trunk_pressure_kpa=320.0,
    )
    assert report_leak.subsurface_leak_detected is True
    assert report_leak.emergency_shutoff_required is True
    assert report_leak.fault_zone_ids == ("lawn_1",)

    # Case 2: Uncommanded trunk flow across 2 consecutive polls with all valves shut
    idle_zone = ZoneLiveState(
        spec=specs["lawn_1"],
        valve_is_on=False,
        top_75mm_vwc=25.0,
        bot_190mm_vwc=26.0,
    )
    report_idle_flow = evaluate_hydraulic_safety(
        [idle_zone],
        master_valve_is_on=False,
        expected_flow_lpm=0.0,
        trunk_flow_lpm=2.4,
        trunk_pressure_kpa=300.0,
        idle_flow_consecutive_polls=2,
    )
    assert report_idle_flow.trunk_idle_flow_leak is True
    assert report_idle_flow.emergency_shutoff_required is True

    # Case 3: Primed running zone experiences pressure collapse + burst over-flow
    running_zone = ZoneLiveState(
        spec=specs["lawn_1"],
        valve_is_on=True,
        active_seconds=45.0,
        top_75mm_vwc=20.0,
        bot_190mm_vwc=22.0,
    )
    report_burst = evaluate_hydraulic_safety(
        [running_zone],
        master_valve_is_on=True,
        expected_flow_lpm=14.0,
        trunk_flow_lpm=28.5,
        trunk_pressure_kpa=125.0,
        min_operating_pressure_kpa=180.0,
    )
    assert report_burst.low_pressure_fault is True
    assert report_burst.over_flow_burst_fault is True
    assert report_burst.emergency_shutoff_required is True

    # Case 4: Primed running zone experiences pump dry-run (< 0.8 L/min)
    report_dry = evaluate_hydraulic_safety(
        [running_zone],
        master_valve_is_on=True,
        expected_flow_lpm=14.0,
        trunk_flow_lpm=0.2,
        trunk_pressure_kpa=210.0,
    )
    assert report_dry.dry_run_fault is True
    assert report_dry.emergency_shutoff_required is True


def test_foundation_as2870_differential_spread_and_idw_field(
    sample_zone_specs: list[ZoneSpec],
) -> None:
    specs = {s.zone_id: s for s in sample_zone_specs}
    zones = [
        ZoneLiveState(
            spec=specs["foundation_north"],
            top_75mm_vwc=19.0,
            bot_190mm_vwc=18.5,
        ),
        ZoneLiveState(
            spec=specs["foundation_south"],
            top_75mm_vwc=30.0,
            bot_190mm_vwc=31.0,
        ),
        ZoneLiveState(
            spec=specs["lawn_1"],
            top_75mm_vwc=16.0,
            bot_190mm_vwc=21.0,
        ),
        ZoneLiveState(
            spec=specs["lawn_2"],
            top_75mm_vwc=28.0,
            bot_190mm_vwc=27.0,
        ),
    ]

    foundation = evaluate_foundation_stability(
        zones,
        foundation_min_vwc=22.0,
        foundation_max_vwc=34.0,
        spread_alert_vwc=10.0,
    )
    assert foundation.monitored_pit_count == 2
    assert foundation.differential_spread_vwc == 12.5
    assert foundation.differential_movement_risk is True
    assert foundation.desiccated_zone_ids == ("foundation_north",)

    field = estimate_moisture_field_idw(zones, grid_cols=5, grid_rows=5)
    assert field.sample_count == 4
    assert field.mean_top_75mm_vwc == 23.2
    assert field.driest_estimated_vwc is not None
    assert field.wettest_estimated_vwc is not None
    assert field.driest_estimated_vwc < field.mean_top_75mm_vwc < field.wettest_estimated_vwc
    assert len(field.grid_top_vwc) == 5
    assert len(field.grid_top_vwc[0]) == 5
