---
title: Automate Mum and Dad's house
summary: Site configurations, ESPHome 802.11s node definitions, and Home Assistant dashboards for a 4,017 square metre acreage in Cedar Vale powered by belikh/garden.
status: draft
---

## Overview

This repository holds the site-specific ESPHome node files, Home Assistant helpers, and `/garden-control` Lovelace dashboard for a 4,017 m² acreage in Cedar Vale, Queensland. All reusable KiCad 10 PCBs (`jup-garden-node-s3`, `jup-irr-ant-24`, `jup-irr-probe-bridge`), screwless SolidCraft Toro `1012765` CAD models, composable ESPHome `802.11s` packages, and the `jupiter_garden` HACS integration live in [belikh/garden](https://github.com/belikh/garden).

Every buried Toro `1012765` pit on the property runs `jup-garden-node-s3` powered over a two-wire `12 to 48 VDC` cable co-laid in the water trenches. Nodes mesh over `esp32-open-mac` IEEE 802.11s without proprietary radio blobs. One `1"` brass Hall turbine flow meter and one `0 to 600 kPa` pressure sensor sit on the pump-shed root node. From that single trunk pair, `jupiter_garden` packs zones inside a `32.0 L/min` pump envelope, auto-learns per-zone flows, separates clogged drippers from dirty filters, and guards house-slab reactive clay.

:::see-also
- [[guides/cedar-vale-deployment|Flash Cedar Vale nodes and configure Home Assistant]]
:::
