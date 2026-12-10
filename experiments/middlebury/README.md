# Middlebury stereo

The public entry point is `scripts/run_middlebury.py`, configured by
`configs/middlebury.yaml`. It runs the shared BM or SGBM implementation on the
15 quarter-resolution Middlebury training scenes and reports disparity MAE
together with valid coverage.

```bash
python scripts/run_middlebury.py --all
python scripts/run_middlebury.py --method bm --all
```

Generated arrays, previews, and per-scene metadata are written beneath
`outputs/middlebury/` and are not committed.

