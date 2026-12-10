# NYU Depth V2

The public entry point is `scripts/run_nyu.py`, configured by
`configs/nyu_unidepth.yaml`. The model receives RGB only. Test ground truth is
used for final evaluation, never as model input or for scale fitting.

```bash
python scripts/run_nyu.py --check-data
python scripts/run_nyu.py --split test --limit 0
```

The course evaluator uses the fixed crop and metric-depth range documented in
`docs/evaluation_protocol.md`. See the [source index](../sources.md) for the
development evidence and test rerun prerequisites.

