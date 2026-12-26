"""Pure-Python closed-loop hydraulic, wetting-front, leak, foundation, and IDW moisture engine."""

from __future__ import annotations

from collections.abc import Sequence

from .const import (
    DEFAULT_DEEP_PERCOLATION_DELTA_VWC,
    DEFAULT_FOUNDATION_MAX_VWC,
    DEFAULT_FOUNDATION_MIN_VWC,
    DEFAULT_FOUNDATION_SPREAD_ALERT_VWC,
    DEFAULT_IDLE_FLOW_LEAK_LPM,
    DEFAULT_PRIMING_GRACE_SEC,
)
from .models import (
    FoundationReport,
    HydraulicBatchPlan,
    MoistureFieldReport,
    SafetyReport,
    ZoneLiveState,
)


def _should_cutoff_active_zone(
    z: ZoneLiveState,
    *,
    rain_inhibit: bool,
    foundation_max_vwc: float,
    deep_percolation_delta_vwc: float,
) -> bool:
    """Return True when a running zone must shut off immediately."""
    if z.mesh_connected is False:
        return True
    if z.active_seconds >= z.spec.max_runtime_min * 60.0:
        return True
    if rain_inhibit and not z.spec.is_foundation_perimeter:
        return True
    if z.wetting_cutoff_reached:
        return True
    if z.top_75mm_vwc is not None and z.top_75mm_vwc >= z.spec.target_vwc_pct:
        return True
    if (
        z.spec.is_foundation_perimeter
        and z.bot_190mm_vwc is not None
        and z.bot_190mm_vwc >= foundation_max_vwc
    ):
        return True
    return (
        z.bot_190mm_vwc is not None
        and z.start_bot_190mm_vwc is not None
        and (z.bot_190mm_vwc - z.start_bot_190mm_vwc) >= deep_percolation_delta_vwc
    )


def _zone_needs_water(
    z: ZoneLiveState,
    *,
    rain_inhibit: bool,
    foundation_min_vwc: float,
    foundation_max_vwc: float,
) -> tuple[bool, float]:
    """Return (needs_water, moisture_deficit_pct) for an idle zone."""
    if z.mesh_connected is False or z.wetting_cutoff_reached or z.subsurface_leak_alert:
        return (False, 0.0)
    if z.spec.is_foundation_perimeter:
        if z.bot_190mm_vwc is not None and z.bot_190mm_vwc >= foundation_max_vwc:
            return (False, 0.0)
        if z.bot_190mm_vwc is not None and z.bot_190mm_vwc < foundation_min_vwc:
            return (True, foundation_min_vwc - z.bot_190mm_vwc)
        return (False, 0.0)

    if rain_inhibit:
        return (False, 0.0)
    if z.top_75mm_vwc is None:
        return (False, 0.0)
    if z.top_75mm_vwc <= z.spec.trigger_vwc_pct:
        return (True, max(0.1, z.spec.target_vwc_pct - z.top_75mm_vwc))
    return (False, 0.0)


def plan_hydraulic_batch(
    zones: Sequence[ZoneLiveState],
    *,
    schedule_enabled: bool,
    rain_inhibit: bool = False,
    max_flow_lpm: float = 32.0,
    max_concurrent_valves: int = 5,
    foundation_min_vwc: float = DEFAULT_FOUNDATION_MIN_VWC,
    foundation_max_vwc: float = DEFAULT_FOUNDATION_MAX_VWC,
    deep_percolation_delta_vwc: float = DEFAULT_DEEP_PERCOLATION_DELTA_VWC,
) -> HydraulicBatchPlan:
    """Pack concurrent thirsty zones inside the pump's sweet-spot hydraulic envelope."""
    if not schedule_enabled:
        to_close = tuple(z.spec.zone_id for z in zones if z.valve_is_on)
        return HydraulicBatchPlan(
            active_zone_ids=(),
            queued_zone_ids=(),
            cutoff_zone_ids=to_close,
            zones_to_open=(),
            zones_to_close=to_close,
            expected_flow_lpm=0.0,
            master_valve_open=False,
        )

    continuing: list[ZoneLiveState] = []
    cutoffs: list[str] = []
    candidates: list[tuple[int, float, ZoneLiveState]] = []

    for z in zones:
        if z.valve_is_on:
            if _should_cutoff_active_zone(
                z,
                rain_inhibit=rain_inhibit,
                foundation_max_vwc=foundation_max_vwc,
                deep_percolation_delta_vwc=deep_percolation_delta_vwc,
            ):
                cutoffs.append(z.spec.zone_id)
            else:
                continuing.append(z)
        else:
            thirsty, deficit = _zone_needs_water(
                z,
                rain_inhibit=rain_inhibit,
                foundation_min_vwc=foundation_min_vwc,
                foundation_max_vwc=foundation_max_vwc,
            )
            if thirsty:
                candidates.append((z.spec.priority, deficit, z))

    # Keep continuing healthy zones first to prevent valve chatter, trimmed to flow/count budget.
    continuing.sort(key=lambda item: item.spec.priority, reverse=True)
    selected: list[ZoneLiveState] = []
    flow_used = 0.0

    for z in continuing:
        fits_count = len(selected) < max_concurrent_valves
        fits_flow = (flow_used + z.spec.design_flow_lpm <= max_flow_lpm) or not selected
        if fits_count and fits_flow:
            selected.append(z)
            flow_used += z.spec.design_flow_lpm
        else:
            cutoffs.append(z.spec.zone_id)

    # Sort queued candidates by (priority DESC, deficit DESC) and knapsack-pack remaining flow.
    candidates.sort(key=lambda row: (row[0], row[1]), reverse=True)
    queued_ids: list[str] = []

    for _prio, _deficit, z in candidates:
        fits_count = len(selected) < max_concurrent_valves
        fits_flow = (flow_used + z.spec.design_flow_lpm <= max_flow_lpm) or (
            not selected and z.spec.design_flow_lpm <= max_flow_lpm * 1.25
        )
        if fits_count and fits_flow:
            selected.append(z)
            flow_used += z.spec.design_flow_lpm
        else:
            queued_ids.append(z.spec.zone_id)

    selected_ids = tuple(z.spec.zone_id for z in selected)
    selected_set = set(selected_ids)
    to_open = tuple(z.spec.zone_id for z in selected if not z.valve_is_on)
    to_close = tuple(
        z.spec.zone_id for z in zones if z.valve_is_on and z.spec.zone_id not in selected_set
    )

    return HydraulicBatchPlan(
        active_zone_ids=selected_ids,
        queued_zone_ids=tuple(queued_ids),
        cutoff_zone_ids=tuple(cutoffs),
        zones_to_open=to_open,
        zones_to_close=to_close,
        expected_flow_lpm=round(flow_used, 2),
        master_valve_open=bool(selected_ids),
    )


def evaluate_hydraulic_safety(
    zones: Sequence[ZoneLiveState],
    *,
    master_valve_is_on: bool,
    expected_flow_lpm: float,
    trunk_flow_lpm: float | None,
    trunk_pressure_kpa: float | None,
    min_operating_pressure_kpa: float = 180.0,
    idle_leak_threshold_lpm: float = DEFAULT_IDLE_FLOW_LEAK_LPM,
    idle_flow_consecutive_polls: int = 0,
    priming_grace_sec: float = DEFAULT_PRIMING_GRACE_SEC,
) -> SafetyReport:
    """Detect buried pipe leaks, uncommanded flow, pump dry-run, or burst laterals."""
    any_zone_open = any(z.valve_is_on for z in zones)
    max_open_sec = max((z.active_seconds for z in zones if z.valve_is_on), default=0.0)
    primed = any_zone_open and max_open_sec >= priming_grace_sec

    leak_zones: list[str] = []
    for z in zones:
        inverted_gradient_leak = (
            not z.valve_is_on
            and z.top_75mm_vwc is not None
            and z.bot_190mm_vwc is not None
            and z.bot_190mm_vwc >= 38.0
            and (z.bot_190mm_vwc - z.top_75mm_vwc) >= 14.0
        )
        if z.subsurface_leak_alert or inverted_gradient_leak:
            leak_zones.append(z.spec.zone_id)

    subsurface_leak = bool(leak_zones)
    trunk_idle_leak = (
        not any_zone_open
        and not master_valve_is_on
        and trunk_flow_lpm is not None
        and trunk_flow_lpm >= idle_leak_threshold_lpm
        and idle_flow_consecutive_polls >= 2
    )
    low_pressure = (
        primed
        and trunk_pressure_kpa is not None
        and trunk_pressure_kpa < min_operating_pressure_kpa
    )
    dry_run = (
        primed and trunk_flow_lpm is not None and expected_flow_lpm >= 3.0 and trunk_flow_lpm < 0.8
    )
    over_flow = (
        primed
        and trunk_flow_lpm is not None
        and expected_flow_lpm > 0.0
        and trunk_flow_lpm > max(expected_flow_lpm * 1.5, expected_flow_lpm + 10.0)
    )

    reasons: list[str] = []
    if subsurface_leak:
        reasons.append(f"Subsurface inverted-gradient leak at {', '.join(leak_zones)}")
    if trunk_idle_leak and trunk_flow_lpm is not None:
        reasons.append(
            f"Uncommanded trunk flow ({trunk_flow_lpm:.1f} L/min) with all valves closed"
        )
    if low_pressure and trunk_pressure_kpa is not None:
        reasons.append(
            f"Line pressure collapse "
            f"({trunk_pressure_kpa:.0f} kPa < {min_operating_pressure_kpa:.0f} kPa)"
        )
    if dry_run and trunk_flow_lpm is not None:
        reasons.append(
            f"Pump dry-run / airlock "
            f"({trunk_flow_lpm:.1f} L/min vs {expected_flow_lpm:.1f} L/min expected)"
        )
    if over_flow and trunk_flow_lpm is not None:
        reasons.append(
            f"Burst lateral over-flow "
            f"({trunk_flow_lpm:.1f} L/min vs {expected_flow_lpm:.1f} L/min expected)"
        )

    active_ids = tuple(z.spec.zone_id for z in zones if z.valve_is_on)
    fault_ids = tuple(leak_zones) if leak_zones else active_ids
    shutoff = subsurface_leak or trunk_idle_leak or low_pressure or dry_run or over_flow

    return SafetyReport(
        subsurface_leak_detected=subsurface_leak,
        trunk_idle_flow_leak=trunk_idle_leak,
        low_pressure_fault=low_pressure,
        dry_run_fault=dry_run,
        over_flow_burst_fault=over_flow,
        emergency_shutoff_required=shutoff,
        fault_zone_ids=fault_ids,
        fault_reason="; ".join(reasons),
    )


def evaluate_foundation_stability(
    zones: Sequence[ZoneLiveState],
    *,
    foundation_min_vwc: float = DEFAULT_FOUNDATION_MIN_VWC,
    foundation_max_vwc: float = DEFAULT_FOUNDATION_MAX_VWC,
    spread_alert_vwc: float = DEFAULT_FOUNDATION_SPREAD_ALERT_VWC,
) -> FoundationReport:
    """Evaluate AS 2870 reactive-clay slab-perimeter moisture uniformity at 190 mm depth."""
    perimeter = [z for z in zones if z.spec.is_foundation_perimeter and z.bot_190mm_vwc is not None]
    if not perimeter:
        return FoundationReport(
            monitored_pit_count=0,
            min_190mm_vwc=None,
            max_190mm_vwc=None,
            mean_190mm_vwc=None,
            differential_spread_vwc=None,
            differential_movement_risk=False,
        )

    values = [float(z.bot_190mm_vwc) for z in perimeter if z.bot_190mm_vwc is not None]
    min_v = round(min(values), 1)
    max_v = round(max(values), 1)
    mean_v = round(sum(values) / len(values), 1)
    spread = round(max_v - min_v, 1)

    desiccated = tuple(
        z.spec.zone_id
        for z in perimeter
        if z.bot_190mm_vwc is not None and z.bot_190mm_vwc < foundation_min_vwc
    )
    oversaturated = tuple(
        z.spec.zone_id
        for z in perimeter
        if z.bot_190mm_vwc is not None and z.bot_190mm_vwc > foundation_max_vwc
    )

    return FoundationReport(
        monitored_pit_count=len(perimeter),
        min_190mm_vwc=min_v,
        max_190mm_vwc=max_v,
        mean_190mm_vwc=mean_v,
        differential_spread_vwc=spread,
        differential_movement_risk=(len(perimeter) >= 2 and spread >= spread_alert_vwc),
        desiccated_zone_ids=desiccated,
        oversaturated_zone_ids=oversaturated,
    )


def estimate_moisture_field_idw(
    zones: Sequence[ZoneLiveState],
    *,
    grid_cols: int = 6,
    grid_rows: int = 6,
) -> MoistureFieldReport:
    """Estimate property-wide moisture gaps via 2D Inverse-Distance Weighting (1 / (d^2 + 1))."""
    top_samples = [
        (z.spec.x_m, z.spec.y_m, float(z.top_75mm_vwc)) for z in zones if z.top_75mm_vwc is not None
    ]
    bot_samples = [float(z.bot_190mm_vwc) for z in zones if z.bot_190mm_vwc is not None]

    mean_top = round(sum(s[2] for s in top_samples) / len(top_samples), 1) if top_samples else None
    mean_bot = round(sum(bot_samples) / len(bot_samples), 1) if bot_samples else None

    if not top_samples:
        return MoistureFieldReport(
            sample_count=0,
            mean_top_75mm_vwc=None,
            mean_bot_190mm_vwc=mean_bot,
            driest_estimated_vwc=None,
            driest_xy_m=None,
            wettest_estimated_vwc=None,
        )

    xs = [s[0] for s in top_samples]
    ys = [s[1] for s in top_samples]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    span_x = max(1.0, max_x - min_x)
    span_y = max(1.0, max_y - min_y)

    rows_out: list[tuple[float, ...]] = []
    driest_val = 999.0
    wettest_val = -999.0
    driest_xy: tuple[float, float] = (round(min_x, 1), round(min_y, 1))

    for r_idx in range(grid_rows):
        gy = min_y + (r_idx / max(1, grid_rows - 1)) * span_y
        row_vals: list[float] = []
        for c_idx in range(grid_cols):
            gx = min_x + (c_idx / max(1, grid_cols - 1)) * span_x
            num = 0.0
            den = 0.0
            for sx, sy, sv in top_samples:
                d2 = (gx - sx) ** 2 + (gy - sy) ** 2
                w = 1.0 / (d2 + 1.0)
                num += w * sv
                den += w
            est = round(num / den, 1)
            row_vals.append(est)
            if est < driest_val:
                driest_val = est
                driest_xy = (round(gx, 1), round(gy, 1))
            if est > wettest_val:
                wettest_val = est
        rows_out.append(tuple(row_vals))

    return MoistureFieldReport(
        sample_count=len(top_samples),
        mean_top_75mm_vwc=mean_top,
        mean_bot_190mm_vwc=mean_bot,
        driest_estimated_vwc=driest_val,
        driest_xy_m=driest_xy,
        wettest_estimated_vwc=wettest_val,
        grid_top_vwc=tuple(rows_out),
    )
