# Course video

The public entry point is `scripts/run_course_video.py`, configured by
`configs/course_video.yaml`.

```bash
python scripts/run_course_video.py framewise
python scripts/run_course_video.py video
```

Both modes use the same decoded clip. The linked source contains 70 frames
rather than the requested 100; the pipeline uses all available frames without
duplication. See the [source index](../sources.md) for the original workflow
and the inputs needed to rerun the final H+ refinement.

