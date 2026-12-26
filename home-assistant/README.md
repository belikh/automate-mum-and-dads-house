# Stage 3: Home Assistant Hydraulic, Moisture, Foundation & Lighting Control

Stage 3 pairs a HACS-installable custom integration (`custom_components/jupiter_garden/`) with native Home Assistant blueprints, persistent helpers, and a 4-view Lovelace dashboard (`home-assistant/`).

## Subsystems

1. **Pump-Envelope Multi-Zone Knapsack Scheduler (`custom_components/jupiter_garden/engine.py`):**
   - Packs `1 to 5` thirsty zones concurrently inside the ALDI Gardenline `1100 W` pump sweet spot (`<= 32.0 L/min` at `>= 180 kPa`), watering only zones whose `75 mm` Grade 316L probe drops below `trigger_vwc_pct` while `802.11s` `mesh_peer_link` is `on`.
   - Cuts off each individual running zone as soon as its `75 mm` probe reaches `target_vwc_pct` OR its `190 mm` deep probe rises by `>= +3.0%` (vertical wetting-front arrival, preventing deep percolation loss) and back-fills freed flow capacity with queued thirsty zones.
2. **Hydraulic Safety & Subsurface Pipe-Leak Supervisor:**
   - Shuts all zone valves and the master manifold valve, latches a fault, and fires `jupiter_garden_fault` on inverted-gradient buried pipe leaks (`190 mm >= 38%` while `>= 14%` wetter than `75 mm` with valves closed), uncommanded trunk flow (`>= 1.5 L/min` with all valves off), line pressure collapse (`< 180 kPa`), pump dry-run (`< 0.8 L/min`), or burst lateral over-flow (`> 1.5x` expected flow).
3. **AS 2870 Reactive-Clay Slab-Perimeter Guard & 2D IDW Moisture Field:**
   - Tracks `190 mm` subsoil moisture spread (`max - min`) across house-perimeter pits to flag differential reactive-clay shrink/swell risk (`>= 10% VWC` spread) and estimates property-wide moisture gaps on a 2D Inverse-Distance-Weighted (`1 / (d² + 1)`) grid.
4. **Native Blueprints, Helpers & `garden-control` Dashboard:**
   - `blueprints/automation/jupiter_garden/motion_guided_wled_pathway.yaml` — `24 GHz` mmWave motion-guided WLED lighting (waking `U3` via `GPIO21` on footsteps after sunset and returning to `< 15 µA` sleep on clear).
   - `blueprints/automation/jupiter_garden/scheduled_dawn_moisture_cycle.yaml` — Pre-dawn demand irrigation cycle, Mammotion Luba 3 wet-turf pause, and automatic upward `CapBeaconLens` pit-locator strobe on leak/hydraulic faults.
   - `packages/cedar_vale_helpers.yaml` & `dashboards/garden-control.yaml` — Persistent helpers and 4-view Lovelace YAML dashboard (`url_path: garden-control`).
