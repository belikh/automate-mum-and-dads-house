# Stage 2: ESPHome + esp32-open-mac 802.11s Mesh Firmware

Modular `ESPHome 2026.12+` (`esp-idf`, `CONFIG_APP_NO_BLOBS=y`) packages and Cedar Vale Lot 13 node configurations for `JUP-GARDEN-NODE-S3` Rev B.

## Packages (`firmware/packages/`)

- `board_jup_garden_node_s3.yaml` — `ESP32-S3-WROOM-1U-N16R8` (`16 MB` Flash with `partitions.csv`, `8 MB` Octal PSRAM at `80 MHz`, `USB_SERIAL_JTAG`), `12–48 VDC` input bus `ADC1` divider (`GPIO8`), `+5V_LED` buck rail monitor (`GPIO3`), and sealed diving-bell MCU die temperature.
- `mesh_80211s.yaml` — `openmac_wifi` (`mode: MESH`, `SAE Group 19`, `HT20`, `A-MPDU`, hardware `CCMP`), `mesh_connected` binary sensor, `on_mesh_disconnected` instant valve shutoff, `reboot_timeout: 0s`, and encrypted Home Assistant API + OTA.
- `valves_and_hydraulics.yaml` — Dual normally-closed `12 VDC` solenoid outputs (`GPIO4`, `GPIO15`, `restore_mode: ALWAYS_OFF`), `GPIO5` `1 kHz` LEDC hardware charge-pump watchdog (enabled only while `mesh_peer_link && ha_api.is_connected() && any_valve_open`), autonomous max-runtime cutoff (`default 15–90 min`), `GPIO14` `PCNT` Hall water flow meter (`L/min` + total `L`), and `GPIO1` line pressure sensor (`kPa`).
- `soil_dual_tdt.yaml` — Dual-depth `100 MHz / 64` Grade 316L waveguides on `ESP32-S3` hardware `PCNT` (`GPIO6` Top `75 mm` and `GPIO2` Bottom `190 mm`, `internal_filter: 0us`), `GPIO7` `10 kΩ` `0.1%` NTC temperature compensation, vertical wetting-front cutoff sensor, and inverted-gradient underground pipe-leak detector (`190 mm` wet while `75 mm` dry).
- `wled_and_locator.yaml` — Upward-pointing top-cap pit-locator beacon (`GPIO46` -> `74AHCT125` Gate 4 -> `J8` Pin 3 on always-on `+5V_SYS`, `2× WS2812B 5050` with 3-minute auto-off `"Locate Pit Strobe"` and red `"Leak Alert Pulse"`), plus three WLED/E1.31 garden channels (`GPIO16` `12 V`, `GPIO17` `5 V`, `GPIO18` `5 V`, `rmt_symbols: 48` each) with automatic `GPIO21` `< 15 µA` buck shutdown.
- `mmwave_cap_radar.yaml` — Angled `HLK-LD2410B/C` `24 GHz` radar inside `ToroTraversableCap` (`GPIO43/44/11` at `256000` baud) with Gate 0 (`0–0.75 m`) thresholds exposed to blank grass and Mammotion Luba 3 passes.
- `mmwave_post_ld2450.yaml` — Drop-in replacement for nodes wired to a post- or eave-mounted `mmwave-radome-pod` (`HLK-LD2450` 3-target X/Y tracking with native polygon zones).
- `expansion_gpio.yaml` — `J9` `I2C` (`GPIO12/13`), `J10` garden buttons (`GPIO9/10`), and `J11` 7-pin digital expansion (`GPIO38..42, 47, 48`).

## Node Configurations

- `pump-shed-root.yaml` — Elevated Irrigation Pump (`x = 75.29 m, y = 28.85 m`) `802.11s` HWMP `RANN` mesh root (`is_mesh_root: "true"`), master manifold valve, trunk flow/pressure, and post `LD2450`.
- `pit-lawn-1.yaml` — Buried Toro `1012765` pit for `Lawn 1` sprinklers and `Garden Bed 2` micro-sprays.
- `pit-garden-bed-1.yaml` — Buried Toro `1012765` pit for `Garden Bed 1` C-Frame risers and `Tree 1` root bubblers.
- `pit-foundation-guard.yaml` — House-slab perimeter AS 2870 reactive-clay hydration & subsurface pipe-leak guard pit.

## Validate & Flash

```sh
cd firmware
cp secrets.yaml.example secrets.yaml   # edit real credentials (gitignored)
uvx esphome config pit-lawn-1.yaml
uvx esphome run pit-lawn-1.yaml        # initial flash over J12 USB-C, subsequent OTA over 802.11s mesh
```
