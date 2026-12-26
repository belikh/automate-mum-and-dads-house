---
title: Flash Cedar Vale nodes and configure Home Assistant
summary: Validate the four Cedar Vale ESPHome node files against belikh/garden and load the Home Assistant helpers and dashboard.
order: 10
icon: home
audience: users
status: draft
---

## Flash the Cedar Vale ESPHome nodes

Each YAML file in `firmware/` sets Cedar Vale node substitutions and pulls the reusable packages directly from `https://github.com/belikh/garden.git`.

1. Create `firmware/secrets.yaml` (gitignored) from `firmware/secrets.yaml.example` and paste a generated 32-byte API key plus your 802.11s SAE mesh passphrase:

   ```sh title="Prepare secrets.yaml"
   cd firmware
   cp secrets.yaml.example secrets.yaml
   openssl rand -base64 32
   ```

2. Validate all four Cedar Vale node files against `ESPHome 2026.12+`:

   ```sh title="Validate Cedar Vale ESPHome configs"
   uvx esphome config pump-shed-root.yaml
   uvx esphome config pit-lawn-1.yaml
   uvx esphome config pit-garden-bed-1.yaml
   uvx esphome config pit-foundation-guard.yaml
   ```

   Each run fetches `belikh/garden` and `belikh/esphome-components`, then prints `INFO Configuration is valid!`.

3. Flash initial firmware over `J12` USB-C before inserting the silicone dust plug and snapping the board into `DivingBellHood`. Subsequent updates run over OTA across the `802.11s` mesh.

::graphic rule/end

## Install Jupiter Garden and site dashboard

[![Add to Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=belikh&repository=garden&category=integration)

1. Install **Jupiter Garden** from `https://github.com/belikh/garden` in HACS and restart Home Assistant.
2. Copy `home-assistant/packages/cedar_vale_helpers.yaml` into your Home Assistant `packages/` directory and import the automation blueprints from `belikh/garden`.
3. Add **Jupiter Garden** under **Settings > Devices & services**, bind `pump-shed-root` trunk flow (`J9` `GPIO14`) and trunk pressure (`J10` `GPIO1`), register each Toro pit zone, and load `home-assistant/dashboards/garden-control.yaml` at `/garden-control`.
