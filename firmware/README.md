# Cedar Vale ESPHome 802.11s Mesh Node Configurations

Site node definitions for the 4,017 m² Cedar Vale deployment. Reusable board, 802.11s mesh, hydraulic fail-safe, dual-depth 316L TDT soil, WLED/locator strobe, and `24 GHz` mmWave packages are imported directly over Git from [`belikh/garden`](https://github.com/belikh/garden).

## Nodes

- `pump-shed-root.yaml` — In-ground pump-shed `802.11s` HWMP `RANN` mesh root (`is_mesh_root: "true"`), master trunk solenoid, `1"` Hall flow turbine (`J9` `GPIO14`), `0 to 600 kPa` pressure transducer (`J10` `GPIO1`), and in-cap `38°` upward-angled `LD2450`.
- `pit-lawn-1.yaml` — Buried Toro `1012765` pit for `Lawn 1` sprinklers and `Garden Bed 2` micro-sprays.
- `pit-garden-bed-1.yaml` — Buried Toro `1012765` pit for `Garden Bed 1` risers and `Tree 1` root bubblers.
- `pit-foundation-guard.yaml` — House-slab perimeter AS 2870 reactive-clay hydration and subsurface pipe-leak guard pit.

## Validate & Flash

```sh
cp secrets.yaml.example secrets.yaml   # edit real credentials (gitignored)
uvx esphome config pump-shed-root.yaml
uvx esphome config pit-lawn-1.yaml
uvx esphome config pit-garden-bed-1.yaml
uvx esphome config pit-foundation-guard.yaml
```
