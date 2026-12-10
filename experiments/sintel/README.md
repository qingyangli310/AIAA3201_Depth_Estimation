# MPI Sintel

The final Part 3 experiment applies non-recursive, two-sided fusion with
flow-guided same-layer sampling to Depth Pro 2-H+ inverse-depth predictions.

- Configuration: `configs/sintel_same_layer.yaml`
- Public fusion entry point: `scripts/run_sintel.py`
- Public evaluation entry point: `scripts/evaluate_sintel.py`
- Full evidence: [same-layer experiment](same_layer/README.md)

The committed evidence covers all 23 Sintel Clean training sequences and 1,064
frames. Large predictions and cached flow fields are intentionally external.

