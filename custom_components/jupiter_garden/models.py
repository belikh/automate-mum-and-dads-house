"""Data models for the Jupiter Garden Mesh & Hydraulic Control integration."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ZoneSpec:
    """Static hydraulic and soil moisture specification for one irrigated zone or Toro pit."""

    zone_id: str
    name: str
    valve_entity_id: str
    top_vwc_entity_id: str = ""
    bot_vwc_entity_id: str = ""
    wetting_cutoff_entity_id: str = ""
    subsurface_leak_entity_id: str = ""
    mesh_link_entity_id: str = ""
    locate_button_entity_id: str = ""
    design_flow_lpm: float = 10.0
    trigger_vwc_pct: float = 22.0
    target_vwc_pct: float = 30.0
    max_runtime_min: float = 35.0
    priority: int = 50
    x_m: float = 0.0
    y_m: float = 0.0
    is_foundation_perimeter: bool = False

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> ZoneSpec:
        """Build a ZoneSpec from config entry storage."""
        return cls(
            zone_id=str(raw["zone_id"]),
            name=str(raw["name"]),
            valve_entity_id=str(raw["valve_entity_id"]),
            top_vwc_entity_id=str(raw.get("top_vwc_entity_id", "")),
            bot_vwc_entity_id=str(raw.get("bot_vwc_entity_id", "")),
            wetting_cutoff_entity_id=str(raw.get("wetting_cutoff_entity_id", "")),
            subsurface_leak_entity_id=str(raw.get("subsurface_leak_entity_id", "")),
            mesh_link_entity_id=str(raw.get("mesh_link_entity_id", "")),
            locate_button_entity_id=str(raw.get("locate_button_entity_id", "")),
            design_flow_lpm=float(raw.get("design_flow_lpm", 10.0)),
            trigger_vwc_pct=float(raw.get("trigger_vwc_pct", 22.0)),
            target_vwc_pct=float(raw.get("target_vwc_pct", 30.0)),
            max_runtime_min=float(raw.get("max_runtime_min", 35.0)),
            priority=int(raw.get("priority", 50)),
            x_m=float(raw.get("x_m", 0.0)),
            y_m=float(raw.get("y_m", 0.0)),
            is_foundation_perimeter=bool(raw.get("is_foundation_perimeter", False)),
        )


@dataclass
class ZoneLiveState:
    """Live telemetry read from ESPHome entities for one Toro pit / zone."""

    spec: ZoneSpec
    valve_is_on: bool = False
    mesh_connected: bool | None = None
    top_75mm_vwc: float | None = None
    bot_190mm_vwc: float | None = None
    wetting_cutoff_reached: bool = False
    subsurface_leak_alert: bool = False
    active_seconds: float = 0.0
    start_bot_190mm_vwc: float | None = None


@dataclass(frozen=True)
class HydraulicBatchPlan:
    """Result of the pump-envelope multi-zone knapsack scheduler."""

    active_zone_ids: tuple[str, ...]
    queued_zone_ids: tuple[str, ...]
    cutoff_zone_ids: tuple[str, ...]
    zones_to_open: tuple[str, ...]
    zones_to_close: tuple[str, ...]
    expected_flow_lpm: float
    master_valve_open: bool


@dataclass(frozen=True)
class SafetyReport:
    """Hydraulic, dry-run, pressure-drop, and subsurface pipe-leak evaluation."""

    subsurface_leak_detected: bool
    trunk_idle_flow_leak: bool
    low_pressure_fault: bool
    dry_run_fault: bool
    over_flow_burst_fault: bool
    emergency_shutoff_required: bool
    fault_zone_ids: tuple[str, ...] = ()
    fault_reason: str = ""


@dataclass(frozen=True)
class FoundationReport:
    """AS 2870 reactive-clay slab-perimeter moisture balance evaluation."""

    monitored_pit_count: int
    min_190mm_vwc: float | None
    max_190mm_vwc: float | None
    mean_190mm_vwc: float | None
    differential_spread_vwc: float | None
    differential_movement_risk: bool
    desiccated_zone_ids: tuple[str, ...] = ()
    oversaturated_zone_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class MoistureFieldReport:
    """2D Inverse-Distance-Weighted (IDW) property moisture field estimate."""

    sample_count: int
    mean_top_75mm_vwc: float | None
    mean_bot_190mm_vwc: float | None
    driest_estimated_vwc: float | None
    driest_xy_m: tuple[float, float] | None
    wettest_estimated_vwc: float | None
    grid_top_vwc: tuple[tuple[float, ...], ...] = ()


@dataclass(frozen=True)
class GardenSnapshot:
    """Complete coordinator snapshot published to Home Assistant platforms."""

    auto_enabled: bool
    cycle_active: bool
    rain_inhibited: bool
    trunk_flow_lpm: float | None
    trunk_pressure_kpa: float | None
    batch: HydraulicBatchPlan
    safety: SafetyReport
    foundation: FoundationReport
    moisture_field: MoistureFieldReport
    latched_fault_reason: str = ""
    zone_summaries: dict[str, dict[str, Any]] = field(default_factory=dict)
