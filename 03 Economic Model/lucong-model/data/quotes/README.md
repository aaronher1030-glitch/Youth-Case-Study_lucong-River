# Supplier quotes

One CSV per equipment line. The model currently reads quote values from
`config/base.yaml` (`quotes: [min, mid, max]`), not from this folder. This
folder is the evidence store the orchestrator hands over for M5.

Suggested columns:

| column | meaning |
|---|---|
| `line` | equipment line key, e.g. `capex_uv_reactor` |
| `supplier` | supplier name |
| `quote_date` | ISO date |
| `capacity` | rated capacity with unit, e.g. `1000 m3/day` |
| `power_kw` | rated power draw |
| `lamp_life_h` | lamp life in hours |
| `asset_life_y` | supplier-stated asset life in years |
| `price_php` | quoted price, VAT status stated in `notes` |
| `notes` | inclusions, exclusions, validity |
| `status` | `quoted` (real), never `assumed` |

Three quotes per line feed the min/mid/max aggregation in `costs.quote_stats`.
