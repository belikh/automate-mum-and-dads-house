.. raw:: html

   <p align="right">
     <picture>
       <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/belikh/design/latest/packages/graphics/logo/jupiter-logo-dark.svg">
       <img alt="jupiter.au" src="https://raw.githubusercontent.com/belikh/design/latest/packages/graphics/logo/jupiter-logo-light.svg" width="260">
     </picture>
   </p>

   <h1>automate-mum-and-dads-house</h1>

.. meta::
   :description: Universal 12 to 48 VDC screwless 802.11s mesh garden nodes, Luba-traversable Toro 1012765 smart caps, dual-depth 316L soil waveguides, ESPHome firmware, and Home Assistant automation for a 4,017 square metre property in Cedar Vale, Queensland.

Hardware, CAD models, irrigation hydraulics, ESPHome firmware, and Home Assistant control for a 4,017 m² acreage in Cedar Vale, Queensland. Every buried Toro ``1012765`` valve pit runs the same screwless ``ESP32-S3`` board accepting ``12 to 48 VDC`` over a two-wire garden cable co-laid in the water trenches, meshing wirelessly over `esp32-open-mac <https://github.com/belikh/esp32-open-mac>`_ IEEE 802.11s with zero proprietary radio blobs.

`Hardware`_ · `Connectors and GPIO`_ · `Toro pit mount`_ · `Outdoor mmWave`_ · `Firmware and Home Assistant`_ · `Build and test`_

.. raw:: html

   <table>
     <tr align="left"><th>Warning</th></tr>
     <tr><td>

Each node drives normally-closed ``12 VDC`` solenoid valves through a ``1 kHz`` AC-coupled charge-pump gate interlock on ``GPIO5``. If a node drops off the 802.11s mesh or the MCU freezes with its GPIO latched high, the charge pump bleeds out in ``120 ms`` and closes the valve in hardware. Keep non-latching spring-return valves on ``J3`` so power or link loss always shuts water off.

.. raw:: html

   </td></tr>
   </table>

|

.. raw:: html

   <p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-dark.svg"><img alt="" src="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-light.svg" width="50%"></picture></p>

|

Hardware
--------

.. |cpu-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/cpu-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |cpu-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/cpu-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:
.. |wifi-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/wifi-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |wifi-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/wifi-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:
.. |spr-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/sprout-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |spr-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/sprout-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:
.. |bolt-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/bolt-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |bolt-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/bolt-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:
.. |drop-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/drop-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |drop-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/drop-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:
.. |led-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/lightbulb-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |led-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/lightbulb-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:
.. |esp-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/esphome-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |esp-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/esphome-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:
.. |home-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/home-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |home-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/home-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:

Stage 1 covers three KiCad 10 boards for JLCPCB assembly and five 3D-printed parts built in SolidCraft. KiCad Gerbers, Excellon drills, LCSC BOMs, pick-and-place centroids, and SolidCraft STEP/STL files build from scripts in ``hardware/scripts/``. Physical PCB fabrication and bench VNA tuning have not run yet.

.. list-table::
   :header-rows: 1
   :widths: 28 18 54

   * - Part
     - Dimensions
     - Function
   * - |cpu-l| |cpu-d| ``jup-garden-node-s3``
     - 104 × 92 mm (4L ENIG)
     - ``ESP32-S3-WROOM-1U-N16R8``, ``12 to 48 VDC`` dual ``LM76005RNPR`` 95.5% 5 A synchronous bucks (``99%`` duty LDO pass-through at ``12 V``), two valve FETs, three WLED channels, ``5 V`` lid-locator strobe driver, dual-depth ``100 MHz`` TDT soil front-ends, and 11 soldered WAGO blocks.
   * - |wifi-l| |wifi-d| ``jup-irr-ant-24``
     - 64 × 76 mm (2L ENIG)
     - ``TM01`` vertically-polarised planar monopole patch antenna plus two RF-choked upward-pointing ``WS2812B`` ``5050`` pit-locator strobe LEDs (``~40 lm``) behind a stitched ``GND`` via fence.
   * - |spr-l| |spr-d| ``jup-irr-probe-bridge``
     - 44 × 18 mm (2L ENIG)
     - Optional dry-side ``25.0 mm`` pitch ``M4`` clamp bar, drill template, and WAGO lever block for the ``4 mm`` Grade 316L stainless waveguide rods. No PCB ever touches soil.
   * - |home-l| |home-d| ``toro-pit-assembly``
     - Toro ``1012765`` screwless
     - SolidCraft screwless kit: ``ToroTraversableCap`` (``+14 mm`` ``18°`` mower-safe dome with flush stepped T-flange ``CapBeaconLens`` upward light-pipe window and angled ``24 GHz`` mmWave bay), ``DivingBellHood``, and ``TaperLockCradle``.

|

.. raw:: html

   <p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-dark.svg"><img alt="" src="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-light.svg" width="50%"></picture></p>

|

Connectors and GPIO
-------------------

Every field wire lands on a soldered WAGO block aligned along the North and South board edges outside two straight Kapton conformal-coating mask lines. Two TI ``LM76005RNPR`` synchronous buck converters accept ``12 to 48 VDC`` (``10.5 to 56 V`` continuous): ``U2`` regulates ``12.0 V @ 5 A`` (``95.6%`` peak efficiency, entering ``99%`` duty ``68 mohm`` low-dropout pass-through on a ``12 V`` battery or supply) and ``U3`` regulates ``5.0 V @ 5 A`` (``94.8 to 96.4%`` efficiency, ``< 15 uA`` daytime shutdown via ``GPIO21``).

.. list-table::
   :header-rows: 1
   :widths: 22 24 54

   * - Connector
     - WAGO part
     - Pinout and ESP32-S3 mapping
   * - |bolt-l| |bolt-d| ``J1`` / ``J2``
     - ``236-402`` (5.0 mm, 24 A)
     - ``12 to 48 VDC`` two-wire garden cable IN and THRU busbar, ``6.3 A`` fuse, ``SMBJ58CA`` surge TVS, and ``GPIO8`` voltage divider.
   * - |drop-l| |drop-d| ``J3``
     - ``2601-1103`` lever
     - ``+12V``, ``VALVE1-`` (``GPIO4``), ``VALVE2-`` (``GPIO15``), gated by the ``GPIO5`` ``1 kHz`` hardware charge-pump watchdog.
   * - |led-l| |led-d| ``J4`` / ``J5`` / ``J6``
     - ``2601-1103`` lever
     - Three ``5 V`` ``74AHCT125`` buffered WLED outputs with ``3.0 A`` PTC polyfuses: ``J4`` ``12 V`` (``GPIO16``), ``J5`` ``5 V`` (``GPIO17``), ``J6`` ``5 V`` (``GPIO18``).
   * - |spr-l| |spr-d| ``J7``
     - ``2601-1104`` lever
     - Dual-depth ``100 MHz`` AC-coupled 316L TDT soil probes: ``TOP_75mm`` (``/64`` to ``GPIO6`` ``PCNT0``), ``GND``, ``BOT_190mm`` (``/64`` to ``GPIO2`` ``PCNT1``), and ``10k`` NTC (``GPIO7``).
   * - |wifi-l| |wifi-d| ``J8``
     - ``2601-1106`` lever
     - Top-cap umbilical: ``+5V_SYS`` (always-on), ``GND``, ``CAP_BEACON_5V`` (``GPIO46`` upward lid-locator LEDs via ``74AHCT125`` Gate 4), plus ``24 GHz`` mmWave ``TX`` (``GPIO43``), ``RX`` (``GPIO44``), ``OUT`` (``GPIO11``).
   * - |esp-l| |esp-d| ``J9``
     - ``2601-1105`` lever
     - ``+3.3V``, ``GND``, ``I2C_SDA`` (``GPIO12``), ``I2C_SCL`` (``GPIO13``), pulse flow meter or 1-Wire bus (``GPIO14``).
   * - |cpu-l| |cpu-d| ``J10``
     - ``2601-1105`` lever
     - ``GND``, ``GPIO1`` (``ADC1_0`` pressure sensor), ``GPIO9`` (``ADC1_8`` / touch), ``GPIO10`` (``ADC1_9`` / touch), ``+3.3V``.
   * - |cpu-l| |cpu-d| ``J11``
     - ``2601-1108`` lever
     - ``GND`` plus seven general digital PWM, button, or relay pins: ``GPIO38``, ``GPIO39``, ``GPIO40``, ``GPIO41``, ``GPIO42``, ``GPIO47``, ``GPIO48``.

|

Toro pit mount
--------------

The Toro Australia ``1012765`` (Bunnings ``3120955``) ``150 × 150 × 210 mm`` square valve box narrows from a ``175 × 175 mm`` internal base to a ``130 × 130 mm`` top throat at a ``6.11°`` wall draft. The entire internal assembly and replacement top cap snap together without screws:

1. ``TaperLockCradle`` (``122 × 150.5 mm``) tilts diagonally through the ``183.8 mm`` throat diagonal and wedges horizontally onto the tapered walls at ``Z = 100 mm``, leaving the bottom ``98 mm`` open for the ``25 mm`` poly line and ``12 VDC`` solenoid.
2. ``DivingBellHood`` (``120 × 108 × 64 mm``) clicks ``jup-garden-node-s3`` upside-down onto four alignment pins with four cantilever snap-hooks and locks onto two squeeze-release latches on the cradle. Its closed ``3.6 mm`` roof traps an air pocket so floodwater rising from below cannot reach the PCB.
3. ``ToroTraversableCap`` (``154 × 154 mm``) snaps into the ``130 × 130 mm`` Toro collar with four T-lip latches, rising ``+14.0 mm`` in an ``18°`` sloped dome (``11.0 mm`` clear below the Mammotion Luba 3 lowest ``25 mm`` blade height). The dome elevates ``jup-irr-ant-24`` ``+6 mm`` above ground grade and aligns its two upward-pointing ``5050`` RGB strobe LEDs beneath a flush stepped T-flange clear ``CapBeaconLens`` window. You can flash any pit from Home Assistant to locate it in long grass, while a ``1.6 mm`` front ASA facet angles an ``HLK-LD2410B/C`` ``24 GHz`` mmWave sensor across paths.
4. Two pairs of ``4 mm × 180 mm`` Grade 316L rods poke horizontally through ``PG7`` glands in the pit wall at ``75 mm`` depth (root crown wetting front) and ``190 mm`` depth (deep drainage cutoff and buried pipe-leak gradient detection).

|

Outdoor mmWave
--------------

Passive infrared sensors false-trigger outdoors in Queensland sun and cannot see through sealed plastic. ``24 GHz`` FMCW modules (``HLK-LD2410C`` and ``HLK-LD2450``) transmit straight through ``1.6 mm`` ASA without a lens cut-out. Mount ``mmwave-radome-pod`` vertically on a fence post or eave ``150 to 600 mm`` above ground so rain sheets off the vertical ``1.6 mm`` radome window rather than pooling on a flat lid, and mask distant swaying shrubs with ``LD2450`` X/Y exclusion zones.

|

Firmware and Home Assistant
---------------------------

Stage 2 ``ESPHome 2026.12`` ``esp-idf`` packages in ``firmware/packages/`` bind every pit node to ``openmac_wifi`` IEEE 802.11s mesh without proprietary radio blobs. Losing all mesh peers closes both ``12 VDC`` solenoid outputs immediately until the node reconnects and verifies valve state with Home Assistant.

Stage 3 ships as the HACS custom integration ``custom_components/jupiter_garden/`` plus blueprints and a Lovelace dashboard in ``home-assistant/``:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Module
     - Behaviour
   * - |drop-l| |drop-d| ``plan_hydraulic_batch``
     - Packs concurrent thirsty zones inside ``<= 32.0 L/min`` and ``<= 5`` valves using auto-learned per-zone flows, cutting off at ``75 mm`` target ``% VWC`` or ``+3.0%`` ``190 mm`` rise.
   * - |cpu-l| |cpu-d| ``observe_zone_flow_signature``
     - Learns each zone's real ``L/min`` and ``kPa`` from one pump-shed flow and pressure pair (solo runs plus ``Q ~ sqrt(P)`` batch steps) and separates clogged emitters from fouled pump filters.
   * - |bolt-l| |bolt-d| ``evaluate_hydraulic_safety``
     - Latches an emergency shutoff and fires ``jupiter_garden_fault`` on inverted-gradient buried pipe leaks (``190 mm >= 38%`` and ``>= 14%`` above ``75 mm`` while closed), uncommanded idle flow, pressure collapse, dry-run, or lateral burst over-flow.
   * - |home-l| |home-d| ``evaluate_foundation_stability``
     - Tracks AS 2870 reactive-clay ``190 mm`` moisture spread across house-perimeter Toro pits and schedules maintenance pulses below ``22% VWC`` even when open-ground rain inhibit is active.
   * - |spr-l| |spr-d| ``estimate_moisture_field_idw``
     - Computes a 2D inverse-distance-weighted (``1 / (d^2 + 1)``) property moisture grid across all Toro pit coordinates to report the driest un-irrigated gap.
   * - |led-l| |led-d| ``jupiter_garden.locate_pit``
     - Triggers the ``3 min`` ``~40 lm`` upward ``CapBeaconLens`` strobe on a chosen Toro pit or all faulted pits, paired with ``24 GHz`` mmWave pathway WLED blueprints.

|

Build and test
--------------

Regenerate the three KiCad 10 boards, JLCPCB Gerber/BOM/CPL bundles, and SolidCraft STEP/STL/3MF models, validate the ESPHome mesh configs, and run the Home Assistant test suite:

.. code-block:: sh

   python3 hardware/scripts/generate_pcbs.py
   python3 hardware/scripts/generate_enclosure.py
   uv run ruff check .
   uv run mypy
   uv run pytest -q

|

.. raw:: html

   <p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-dark.svg"><img alt="" src="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-light.svg" width="50%"></picture></p>

   <p align="right"><sub>jupiter.au</sub></p>
