# Cedar Vale Home Assistant Deployment

Site helpers and Lovelace dashboard paired with the reusable [`belikh/garden`](https://github.com/belikh/garden) HACS integration (`jupiter_garden`) and blueprints.

1. Add `https://github.com/belikh/garden` in HACS as a custom integration repository and install **Jupiter Garden**.
2. Copy `packages/cedar_vale_helpers.yaml` into your Home Assistant `packages/` folder.
3. Import `dashboards/garden-control.yaml` as a YAML Lovelace dashboard at `url_path: garden-control`.
