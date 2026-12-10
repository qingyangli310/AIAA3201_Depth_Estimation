# Evaluation protocol

## Middlebury

Evaluate disparity MAE on the intersection of finite positive ground truth and
finite nonnegative predictions. Report valid coverage with every MAE because
BM and SGBM may retain different pixels. Average scene summaries equally.

## NYU Depth V2

Use the official 654-image test split, crop `[45:471, 41:601]`, valid ground
truth strictly between 0.001 and 10 metres, and predictions clipped to the same
range. Report equal-image means of AbsRel, RMSE, and delta1. Do not fit scale on
test ground truth.

## Course video

Use fixed clip-level visualization ranges. Motion-aligned depth change is a
diagnostic rather than ground-truth accuracy. Compare methods only under the
same flow, validity mask, and normalization protocol.

## Sintel

The project scorer fits one affine inverse-depth transform per sequence and
method, then measures residual change along ground-truth flow trajectories and
Depth Pro boundary F1. The independent scorer fixes the original-H+ alignment
and common support across variants. Always identify which scorer produced a
number.

The final paper table is sourced from
`experiments/sintel/same_layer/results/same_layer_warp_sintel23.json`.

