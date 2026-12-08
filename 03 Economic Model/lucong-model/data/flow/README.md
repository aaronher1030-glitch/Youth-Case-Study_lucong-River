# Flow measurements

Store weir and bucket field sheets here for M5. The model reads
`q_outlet` and `q_station` from `config/base.yaml`; this folder is the evidence
store.

Suggested columns:

| column | meaning |
|---|---|
| `date` | ISO date |
| `season` | `dry` or `wet` |
| `site` | `outlet` or `station` |
| `method` | `weir`, `bucket`, `float` |
| `q_m3d` | discharge in m3/day |
| `replicates` | number of measurements |
| `uncertainty` | stated range or standard deviation |
| `notes` | tide state, obstructions, weather |
| `status` | `measured` |
