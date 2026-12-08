# Laboratory reports

Store lab reports and extracted sampling sheets here for M5. The model reads
values from `config/base.yaml`, not from this folder; this is the provenance
store.

Suggested columns for an extracted sheet:

| column | meaning |
|---|---|
| `sample_id` | lab or field identifier |
| `date` | ISO date |
| `site` | station, outlet, upstream, downstream |
| `parameter` | `uvt`, `tss`, `fecal_coliform`, ... |
| `value` | numeric result |
| `unit` | `fraction`, `mg/L`, `MPN/100 mL`, ... |
| `method` | analytical method |
| `lab` | laboratory name |
| `report_id` | report or page reference |
| `status` | `measured` |
