.. raw:: html

   <p align="right">
     <picture>
       <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/belikh/design/latest/packages/graphics/logo/jupiter-logo-dark.svg">
       <img alt="jupiter.au" src="https://raw.githubusercontent.com/belikh/design/latest/packages/graphics/logo/jupiter-logo-light.svg" width="260">
     </picture>
   </p>

   <h1>automate-mum-and-dads-house</h1>

.. meta::
   :description: Site ESPHome 802.11s mesh node configurations, Home Assistant helpers, and Lovelace dashboard for a 4,017 square metre property in Cedar Vale powered by belikh/garden.

Site deployment repository for a 4,017 m² acreage in Cedar Vale, Queensland. The reusable ``12 to 48 VDC`` ``jup-garden-node-s3`` KiCad 10 PCBs, SolidCraft screwless Toro ``1012765`` pit CAD, composable ESPHome ``802.11s`` packages, and ``jupiter_garden`` Home Assistant HACS integration live in `belikh/garden <https://github.com/belikh/garden>`_.

`Nodes`_ · `Home Assistant`_ · `Validate`_

|

.. raw:: html

   <p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-dark.svg"><img alt="" src="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-light.svg" width="50%"></picture></p>

|

Nodes
-----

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
.. |drop-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/drop-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |drop-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/drop-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:
.. |home-l| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/home-light.svg#gh-light-mode-only
   :width: 20
   :alt:
.. |home-d| image:: https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/icon/home-dark.svg#gh-dark-mode-only
   :width: 20
   :alt:

Each file in ``firmware/`` imports the composable ``802.11s`` mesh packages directly from ``https://github.com/belikh/garden.git`` over Git:

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Node file
     - Site role
   * - |wifi-l| |wifi-d| ``pump-shed-root.yaml``
     - In-ground pump-shed ``802.11s`` HWMP ``RANN`` root, master manifold solenoid, ``1"`` brass Hall flow turbine (``GPIO14``), ``0 to 600 kPa`` trunk pressure transducer (``GPIO1``), and in-cap ``38°`` upward ``LD2450`` radar.
   * - |drop-l| |drop-d| ``pit-lawn-1.yaml``
     - Buried Toro ``1012765`` pit driving Lawn 1 sprays and Garden Bed 2 micro-sprays, dual-depth ``75 mm`` / ``190 mm`` 316L waveguides, upward ``CapBeaconLens`` strobe, and cap ``24 GHz`` radar.
   * - |spr-l| |spr-d| ``pit-garden-bed-1.yaml``
     - Buried Toro ``1012765`` pit driving Garden Bed 1 risers, Tree 1 root bubblers, dual-depth 316L waveguides, and garden WLED runs.
   * - |home-l| |home-d| ``pit-foundation-guard.yaml``
     - House-slab perimeter AS 2870 reactive-clay hydration monitor, inverted-gradient buried pipe-leak guard, and garden pathway WLED controller.
   * - |spr-l| |spr-d| ``mini-16-verandah-1.yaml``
     - First 16-pot ``jup-garden-mini-16`` silicone pinch-cam submodule (``16x`` ``4 mm`` micro-drip lines, ``16x`` passive ``316L`` hairpin pot stakes, ``YF-S401`` ``mL`` meter) fed by an upstream Toro pit feeder valve.

|

Home Assistant
--------------

Install `belikh/garden <https://github.com/belikh/garden>`_ via HACS, copy ``home-assistant/packages/cedar_vale_helpers.yaml`` into your Home Assistant ``packages/`` folder, and load ``home-assistant/dashboards/garden-control.yaml`` at ``/garden-control``.

|

Validate
--------

Validate all four site node definitions against ``belikh/garden`` and ``belikh/esphome-components``:

.. code-block:: sh

   cd firmware
   cp secrets.yaml.example secrets.yaml
   uvx esphome config pump-shed-root.yaml
   uvx esphome config pit-lawn-1.yaml
   uvx esphome config pit-garden-bed-1.yaml
   uvx esphome config pit-foundation-guard.yaml
   uvx esphome config mini-16-verandah-1.yaml

|

.. raw:: html

   <p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-dark.svg"><img alt="" src="https://raw.githubusercontent.com/belikh/design/latest/packages/github/graphics/rule/end-light.svg" width="50%"></picture></p>

   <p align="right"><sub>jupiter.au</sub></p>
