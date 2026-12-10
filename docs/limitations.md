# Limitations

- The course video contains 70 frames although the brief requests 100.
- Same-layer fusion uses a future frame and is offline rather than causal.
- Optical-flow errors, occlusions, and incorrect current-frame depth can still
  cause temporal fusion failures.
- The main Sintel evidence is a controlled local Depth Pro 2-H+ rerun. It does
  not establish exact equivalence to the model author's published protocol.
- The hidden course evaluation has not been measured.
- Flow-aligned temporal diagnostics do not replace metric ground-truth depth
  accuracy.
- External models have different checkpoints, environments, input resolutions,
  and hardware costs; raw runtime numbers are not hardware-independent ranks.

