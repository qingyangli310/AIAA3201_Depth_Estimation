# Table 4 provenance and cache-only check

The [original December 10 report run](source/hplus_course_rollercoaster_20261210/README.md)
was recovered on upstream commit `3f29398`. Its JSON contains the complete
runtime, fusion settings and 69 temporal transitions. Re-averaging the
transitions reproduced the archived means and the values printed in the
review PDF. The original cache arrays were not available in the accessible
checkout and server project paths checked for this audit.

| Variant | Original archive | Recovered scorer on alternate caches | Earlier approximate CPU check |
| --- | --- | --- | --- |
| Original H+ | 0.9323% / 0.00% / 100.00% | 0.9320% / 0.00% / 100.00% | 0.9239% / 0.00% / 100.00% |
| Boundary Gate | 0.8400% / 9.90% / 99.51% | 0.8426% / 9.60% / 99.51% | 0.8356% / 9.56% / 99.53% |
| Same-Layer Sampling | 0.8311% / 10.86% / 99.68% | 0.8344% / 10.47% / 99.69% | 0.8274% / 10.45% / 99.69% |

Each cell gives temporal change as a percentage of the baseline span,
reduction relative to the corresponding original H+, and edge strength
retained. The unmodified [dedicated scorer](../../scripts/internal/video/evaluate_course_hplus.py)
was run on the same verified source MP4, the earlier retained H+ and
Boundary Gate arrays, and the submission-time Same-Layer array produced from
the earlier caches. It used OpenCV 4.11.0 and NumPy 1.26.4.
The RGB-only validity fraction matched the archive for **all 69 transitions**
(mean 89.9588%). The alternate H+ inverse-depth span was
0.0153471–0.1554003 m⁻¹ versus 0.0165823–0.1575944 m⁻¹ for the original
run. These are different prediction caches. The earlier course H+ run used
PyTorch 2.7.1+cu118, while the report run used 2.9.1+cu126. The individual
effects of source and environment differences on the predictions were not
isolated.

The exploratory calculation preceded discovery of the original scorer.
It used different Farnebäck settings, accepted a wider border, sampled
positive depths at spatial stride four instead of two, and divided
aggregated edge magnitudes instead of averaging frame-wise ratios. Its
91.4798% mean mask coverage is therefore a protocol difference. The
dedicated scorer run above supersedes it for alternate-cache comparison.

## Alternate-cache input SHA-256

- Original H+: `51e0a0a70bad30e0eeadbbf07f27476dabe50edacebc7fb04b9aa8a730b22f4f`
- Boundary Gate: `cf8c2b4e4c89cfa07db52bb25dda88b54d579f0cec7c12ffab35dca82cf1f68a`
- Same-Layer Sampling: `1846ddf314ded66165c58eec278545d65d80a36c4fcadc47ecb9539d4f37ea5a`

The original clip SHA-256 was
`7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8`.
Both checks used saved inverse-depth arrays and CPU Farnebäck diagnostics.
Neither ran Depth Pro 2 or RAFT inference. The original report numbers
remain the values from the historical archive.
