"""Binary sensors for Jupiter Garden Mesh & Hydraulic Control."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import JupiterGardenConfigEntry
from .coordinator import JupiterGardenCoordinator
from .entity import JupiterGardenEntity
from .models import GardenSnapshot


@dataclass(frozen=True, kw_only=True)
class GardenBinarySensorDescription(BinarySensorEntityDescription):
    """Describe a Jupiter Garden binary sensor entity."""

    is_on_fn: Callable[[GardenSnapshot], bool]
    attrs_fn: Callable[[GardenSnapshot], dict[str, Any]] | None = None


BINARY_SENSORS: tuple[GardenBinarySensorDescription, ...] = (
    GardenBinarySensorDescription(
        key="irrigation_cycle_active",
        name="Irrigation Cycle Active",
        device_class=BinarySensorDeviceClass.RUNNING,
        is_on_fn=lambda s: s.cycle_active,
    ),
    GardenBinarySensorDescription(
        key="hydraulic_or_leak_fault",
        name="Hydraulic or Leak Fault",
        device_class=BinarySensorDeviceClass.PROBLEM,
        is_on_fn=lambda s: s.safety.emergency_shutoff_required or bool(s.latched_fault_reason),
        attrs_fn=lambda s: {
            "fault_reason": s.latched_fault_reason or s.safety.fault_reason,
            "fault_zone_ids": list(s.safety.fault_zone_ids),
            "trunk_idle_flow_leak": s.safety.trunk_idle_flow_leak,
            "low_pressure_fault": s.safety.low_pressure_fault,
            "dry_run_fault": s.safety.dry_run_fault,
            "over_flow_burst_fault": s.safety.over_flow_burst_fault,
        },
    ),
    GardenBinarySensorDescription(
        key="subsurface_pipe_leak_detected",
        name="Subsurface Pipe Leak Detected",
        device_class=BinarySensorDeviceClass.MOISTURE,
        is_on_fn=lambda s: s.safety.subsurface_leak_detected,
        attrs_fn=lambda s: {
            "fault_zone_ids": list(s.safety.fault_zone_ids),
        },
    ),
    GardenBinarySensorDescription(
        key="foundation_clay_differential_risk",
        name="Foundation Clay Differential Risk",
        device_class=BinarySensorDeviceClass.PROBLEM,
        is_on_fn=lambda s: s.foundation.differential_movement_risk,
        attrs_fn=lambda s: {
            "differential_spread_vwc": s.foundation.differential_spread_vwc,
            "desiccated_zone_ids": list(s.foundation.desiccated_zone_ids),
            "oversaturated_zone_ids": list(s.foundation.oversaturated_zone_ids),
        },
    ),
)


async def async_setup_entry(
    _hass: HomeAssistant,
    entry: JupiterGardenConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Jupiter Garden binary sensor entities."""
    coord = entry.runtime_data
    async_add_entities(JupiterGardenBinarySensor(coord, desc) for desc in BINARY_SENSORS)


class JupiterGardenBinarySensor(JupiterGardenEntity, BinarySensorEntity):
    """Binary sensor entity backed by JupiterGardenCoordinator."""

    entity_description: GardenBinarySensorDescription

    def __init__(
        self,
        coordinator: JupiterGardenCoordinator,
        description: GardenBinarySensorDescription,
    ) -> None:
        """Initialise the binary sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool:
        """Return True when the binary sensor condition is active."""
        return self.entity_description.is_on_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return extra diagnostic attributes."""
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator.data)
