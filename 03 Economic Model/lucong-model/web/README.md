# Web Dashboard

This folder contains the self-contained, screenshot-ready HTML dashboard for the Lucong River UV disinfection cost-effectiveness model.

## Files

| File | Description |
|------|-------------|
| `dashboard_template.html` | Hand-authored HTML/CSS/JS template. Contains all layout, charts (Chart.js via inline copy), controls, figure presets, and animation logic. **Edit this file** to change the dashboard. |
| `make_dashboard.py` | Python generator. Reads the latest proxy outputs (`../outputs/proxy-demo/`) and `../config/scenarios/proxy.yaml`, reconstructs the scenario config, injects everything as a JSON blob, and writes `dashboard.html`. |
| `dashboard.html` | **Generated artifact** (do not edit directly). Open this file in a browser to view the dashboard. |
| `shots/` | Screenshot-ready PNG exports for paper figures. |

## Build

From the `lucong-model/` folder:

```bash
python make_dashboard.py
```

This writes `web/dashboard.html` (~92 KB). No external dependencies, no CDN, no server required.

## View

**Direct open** (recommended):
- Double-click `dashboard.html`, or
- `start web\dashboard.html` (Windows), `open web/dashboard.html` (macOS), `xdg-open web/dashboard.html` (Linux).

**Via local server** (optional):
```bash
python -m http.server 8765 -d web
# then open http://127.0.0.1:8765/dashboard.html
```

## Figure presets (for paper figures)

Append query parameters to the URL:

| Preset | Query | Shows |
|--------|-------|-------|
| River | `?figure=river` | Animated river schematic + along-reach concentration profile with 200 MPN/100 mL limit line |
| Ranking | `?figure=ranking` | Ranked cost-effectiveness bars with P(cheapest) badges |
| Trade-off | `?figure=tradeoff` | Cost vs reduction scatter with CE contours + UV dose-response curve |
| Uncertainty | `?figure=uncertainty` | Monte Carlo CE histogram with P(cheapest) + sensitivity tornado |

Add `&freeze=1` to:
- Pause the river animation
- Hide KPI card action buttons and top-bar controls
- Produce clean, static captures for figures

Examples:
```
file:///.../lucong-model/web/dashboard.html?figure=river&freeze=1
file:///.../lucong-model/web/dashboard.html?figure=ranking&freeze=1
http://127.0.0.1:8765/dashboard.html?figure=tradeoff&freeze=1
```

## Screenshots

PNGs are saved to `shots/`. Current set (generated from the proxy run):

- `dashboard-full.png` — full dashboard
- `dashboard-river.png` — river preset
- `dashboard-ranking.png` — ranking preset
- `dashboard-tradeoff.png` — trade-off preset
- `dashboard-uncertainty.png` — uncertainty preset

**To regenerate after template or data changes:**
1. `python make_dashboard.py` (from `lucong-model/`)
2. Open the desired preset with `?freeze=1`
3. Hide the OpenCode browser-extension overlay before capture:
   - The extension injects `#wg-activity-pill-root` (a "Create activity" widget)
   - In DevTools Console: `document.getElementById('wg-activity-pill-root')?.remove()`
   - Or add `display: none` for that ID in a temporary style override
4. Capture via DevTools → Capture screenshot, or your preferred headless tool

## Panels → Model outputs

| Panel | Source in proxy outputs |
|-------|-------------------------|
| KPI card ("44.0× limit") | `options.csv` → `uv_outlet` → `c_end` / `limit_river_fc` |
| River schematic + along-reach profile | `options.csv` (all options) + `config/base.yaml` (`limit_river_fc`) |
| Ranked CE bars | `options.csv` → `CE`, `montecarlo.csv` → `p_cheapest` |
| Cost vs reduction scatter | `options.csv` → `A`, `pp`; contours from `CE = A/pp` |
| UV dose-response | `uv_dose.py` formula + proxy `uvt`, `tss`, fitted `LR_max`, `tau` |
| Monte Carlo histogram | `montecarlo_draws.csv` (filtered to `gate_passed=1`) |
| Sensitivity tornado | `sensitivity.csv` → `ce_change_pct` (OAT ±20%) |
| Provenance strip | `run.json` → `provenance_counts` |

## Provenance label

Every figure rendered by the dashboard carries the banner:

> **PROXY — SIMULATED** — 3 verified, 3 quoted, 6 literature, 42 assumed inputs. UV outlet: 8,804 MPN/100 mL (44.0× the 200 MPN/100 mL Class C limit). See `../docs/MONTH1_DATA_PLAN.md` for the data collection plan.

This matches the `illustrative: true` flag in `run.json` and the `proxy.yaml` scenario.

## Editing the dashboard

1. Edit `dashboard_template.html` (HTML, CSS, vanilla JS, inline Chart.js).
2. Run `python make_dashboard.py` from `lucong-model/`.
3. Open `dashboard.html` and verify.
4. Regenerate screenshots if needed.

## Data flow

```
../config/scenarios/proxy.yaml
../outputs/proxy-demo/options.csv
../outputs/proxy-demo/montecarlo.csv
../outputs/proxy-demo/montecarlo_draws.csv
../outputs/proxy-demo/sensitivity.csv
../outputs/proxy-demo/run.json
                    │
                    ▼
         make_dashboard.py (injects JSON)
                    │
                    ▼
         web/dashboard.html (self-contained)
```