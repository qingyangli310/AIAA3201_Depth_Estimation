# Datasets

## Middlebury 2014

Place the 15 quarter-resolution training scenes under
`data/middlebury/trainingQ`. Each scene must contain the rectified stereo pair,
calibration, left-view disparity ground truth, and validity mask expected by
the Middlebury loader.

## NYU Depth V2

Place `nyu_depth_v2_labeled.mat` and the official split files under
`data/nyu`. Image IDs in saved metadata are zero-based. Ground-truth depths and
camera intrinsics are evaluation data and are not model inputs.

## Course video

Decode the linked rollercoaster clip to `data/davis_rollercoaster/frames`. The
available source contains 70 frames at 960 x 540 and 24 fps. Do not duplicate
or interpolate frames to reach the requested 100.

## MPI Sintel

Keep the official Clean RGB frames, depth, optical flow, invalid masks, and
occlusion masks outside Git. Lossless videos used for Depth Pro 2 inference
must be verified against the corresponding Clean PNG frames.

Dataset licenses and download terms remain those of their original providers.
No dataset is redistributed by this repository.

