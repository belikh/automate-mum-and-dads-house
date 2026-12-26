---
title: Automate Mum and Dad's house
summary: Universal 12 to 48 VDC 802.11s mesh garden nodes, dual-depth 316L soil waveguides, and screwless Luba-traversable Toro pit caps for a 4,017 square metre property in Cedar Vale.
status: draft
---

## Overview

This repository holds the hardware designs, SolidCraft mechanical models, ESPHome firmware contracts, and Home Assistant control architecture for a 4,017 m² property at Cedar Vale, Queensland. Every buried Toro `1012765` (`150 x 150 x 210 mm`) valve box runs one universal `ESP32-S3` node powered over a two-wire `12 to 48 VDC` (`10.5 to 56 V` transient-rated) garden cable co-laid in the water trenches.

Nodes form a peer-to-peer IEEE 802.11s wireless mesh using `esp32-open-mac` with zero proprietary radio blobs, replacing buried RS485 signal pairs. Each board drives up to two `12 VDC` solenoid valves with a hardware charge-pump fail-safe, plus three buffered WLED addressable lighting channels fed by `95.5%` synchronous bucks. The board also integrates dual-depth (`75 mm` and `190 mm`) AC-coupled `100 MHz` Grade 316L soil waveguides, a `24 GHz` mmWave radar port, and 11 soldered WAGO blocks exposing all free GPIOs.

:::warning Valve fail-safe requirement
Always wire normally-closed spring-return `12 VDC` solenoid valves to `J3`. Both the ESPHome mesh-disconnect handler and the onboard `1 kHz` charge-pump gate interlock (`GPIO5`) cut coil power within `120 ms` if mesh connectivity drops or the MCU halts.
:::

::graphic rule/end

## Stages

1. **Stage 1 (Hardware and CAD):** KiCad 10 PCBs (`jup-garden-node-s3`, `jup-irr-ant-24`, `jup-irr-probe-bridge`) with JLCPCB bundles, plus the screwless SolidCraft Toro `1012765` diving-bell kit and Luba-traversable smart top cap (`toro-traversable-cap`). Gerbers and CAD files pass DRC (`0` shorts, `0` crossings) and SolidCraft kernel checks locally; physical boards have not been fabricated yet.
2. **Stage 2 (ESPHome firmware):** Validated `ESPHome 2026.12` `esp-idf` packages (`firmware/packages/`) for `openmac_wifi` 802.11s mesh, connectivity-loss valve shutoff, dual-channel `PCNT` soil sensing, upward top-cap pit-locator strobe, WLED outputs, and `24 GHz` radar.
3. **Stage 3 (Home Assistant control):** HACS custom integration (`custom_components/jupiter_garden/`), blueprints, and Lovelace dashboard in `home-assistant/`. They run pump-envelope knapsack scheduling, dual-depth wetting-front cutoffs, subsurface leak shutoff, AS 2870 foundation moisture balancing, 2D IDW gap mapping, and WLED pathways.

:::see-also
- [[concepts/hardware-architecture|Hardware architecture and RF physics]]
- [[reference/pinout-and-connectors|Pinout, WAGO blocks, and BOM]]
- [[guides/jlcpcb-and-assembly|Build JLCPCB files and print the Toro pit kit]]
- [[guides/esphome-mesh-firmware|Build and flash Stage 2 ESPHome 802.11s mesh firmware]]
- [[guides/home-assistant-control|Configure Stage 3 Home Assistant hydraulic and moisture control]]
:::
