# AIAA3201 Final Submission Check

This checklist reconciles the AIAA3201 Course Syllabus, the Project 3
Instruction and the Project Reminder. The reminder lists December 11 at
11:59 p.m. for Canvas submission. This audit does not verify a Canvas upload
or the presentation portal.

## Required items

| Course requirement | Status | Evidence or remaining work |
| --- | --- | --- |
| Two-student project and an oral presentation | Project materials available. Presentation submission unverified. | The syllabus requires an oral presentation and report. The reminder asks for a five-minute recording per team. Check the separate presentation submission if required by Canvas. |
| CVPR LaTeX report, 6–8 pages excluding references | **Author-approved PDF pending.** | The available review PDF has seven content pages plus references, but its title page shows `Author 1 / Author 2`. Obtain the original compiled PDF with the approved author lines. The author's final PDF and LaTeX source were not available in this checkout. [Paper status](paper/README.md) |
| Abstract and introduction, GitHub link at the end of the abstract, related work, method, experiments and conclusion | Present in the review PDF. Final version pending. | Use the [public delivery repository](https://github.com/qingyangli310/AIAA3201_Depth_Estimation) at the end of the abstract. The review PDF points to the development branch. Verify the required citations, pipeline diagram, qualitative comparisons, ablations, failure cases and limitations in the author-approved copy. See the Boundary F1 wording below. |
| Public code and README with reproducibility instructions | Complete. | [README](README.md), [datasets](docs/datasets.md), [setup](docs/setup.md), [checkpoints](checkpoints/README.md) and [evaluation protocol](docs/evaluation_protocol.md). Models are pretrained and refinement is training-free. Submit the public URL through Canvas. |
| Middlebury trainQ stereo and metric-depth conversion | Archived results verified. | All 15 scene CSV rows per configuration were averaged and matched Table 1 at its printed precision. [Middlebury record](experiments/middlebury/README.md) |
| NYU RGB-only metric evaluation with the official split and course protocol | Archived results verified. | The 795 development and 654 held-out test rows reproduce Table 2 at its printed precision. The test uses metric depth without alignment, the prescribed crop and finite ground-truth range. [NYU record](experiments/nyu/README.md) |
| Framewise DA-V2-S versus VDA-S and representative difficult cases | Complete in the reviewed materials. | Figure 6 and the release depth comparison show the same approved 70-frame clip. The course permits use of all 70 available frames. [Course video](experiments/course_video/README.md) |
| One implemented improvement, controlled comparison, efficiency and failure analysis | Archived evidence checked. | Same-Layer Sampling uses shared H+ predictions and RAFT-Small flow. The 23-sequence, 1,064-frame archive matches Table 3 at its printed precision. The review PDF documents settings, timing, memory and failures. [Sintel record](experiments/sintel/same_layer/README.md) |
| Side-by-side RGB/depth and a depth-aware application in `depth_results.zip` | Complete. | [v1.0 ZIP](https://github.com/qingyangli310/AIAA3201_Depth_Estimation/releases/download/v1.0/depth_results.zip) contains three 70-frame, 24 FPS videos plus the video README. The VDA-S blur is the application. |
| Course AI policy, citations and prompt list | Public disclosure included. | [AI Usage and Prompts](AI_Usage_and_Prompts.md) covers the available records for ChatGPT and Codex and identifies unverified coverage. Confirm any additional team-member use and any AI-generated report artwork before submission. |
| Canvas delivery | **Pending.** | Assemble the report and submission files below after the authors confirm the PDF. No Canvas upload was performed in this audit. |

An arXiv upload, separate project page, and a supplemental demo beyond the
Project 3 video requirements are optional. If an arXiv upload is chosen,
follow the brief's camera-ready and arXiv-ID instructions.

## Section 5.1 Boundary F1 citation

Keep **Depth Pro [1]** as the metric and implementation citation. The
project scorer imports `SI_boundary_F1` from
[Apple's original Depth Pro `boundary_metrics.py`](https://github.com/apple/ml-depth-pro/blob/9e65e4dbe9568d23c546fcec53302b10445e109e/src/depth_pro/eval/boundary_metrics.py)
and applies it per frame, with frame-count-weighted aggregation.
Use **Depth Pro 2 [7]** for the H+ predictions and Apple's published Sintel
comparison. The independent directional edge scorer is a separate check.

Suggested wording for the authors:

> We generate the baseline predictions with Depth Pro 2-H+ [7]. For the
> project scorer, we compute scale-invariant Boundary F1 per frame using the
> original Depth Pro [1] implementation and aggregate scores by frame count.

Link the evaluator code where practical and keep the project scorer's
alignment description separate. The report's existing Boundary F1 citation
[1] is appropriate. No paper citation or value was changed.

## Table 4 status

The [original archive](experiments/course_video/source/hplus_course_rollercoaster_20261210/README.md)
was restored in upstream commit `3f29398`. All 69 saved transition records
re-aggregate to the original temporal means. The original course results
match Table 4 at its printed precision. A new CPU-only run of the
dedicated scorer on the accessible alternate cached arrays matched the
original RGB validity mask but produced slightly different depth scores.
Details and input hashes are in the [Table 4 cache-only audit](experiments/course_video/table4_cache_audit.md).
No model inference or paper-value changes were made.

## Verification scope

| Level | Checks |
| --- | --- |
| Executed on an independent checkout | README package installation with the dev and static extras, `pip check`, 49 unit tests, and `--help` for all five public entry points. Verified CSV averages, the official NYU test split order, Table 4 transition averages and a CPU-only alternate-cache check. |
| Executed against released artifacts | Downloaded the existing v1.0 ZIP, verified its SHA-256 and ZIP integrity, checked the three video streams with FFprobe, and checked the two README images. |
| Static | Checked tracked Markdown relative targets and anchors, the model and dataset command syntax, sensitive credential patterns and private paths in tracked text, and the report tables against saved records. A path-like match in the data guide belongs to the public Middlebury URL. |
| Unverified | End-to-end model inference in the clean environment, independent Table 4 verification on the original archived prediction arrays, authors' approval of a final PDF, and Canvas submissions. |

## Final Canvas file list

1. **Author-approved CVPR report PDF** with real author names, the new public repository link, and the verified citations. This is the remaining required report artifact. Store the original compiled PDF as `paper/report.pdf` if the authors authorize its release.
2. **`depth_results.zip`** from the [new repository's v1.0 release](https://github.com/qingyangli310/AIAA3201_Depth_Estimation/releases/tag/v1.0). Keep this ZIP intact inside an outer submission bundle if Canvas uses the reminder's single-ZIP packaging.
3. **Public code repository URL** for [AIAA3201_Depth_Estimation](https://github.com/qingyangli310/AIAA3201_Depth_Estimation) in the report abstract and the Canvas link field or a small link file in the outer bundle. The instruction directs students to the public repository for source code.
4. **`AI_Usage_and_Prompts.md`** as an AI disclosure attachment or a file in the outer bundle, subject to Canvas upload options.
5. **Five-minute team presentation recording**, if pending in its separate presentation submission. The 70-frame depth-results clip serves the Project 3 demo requirement.
