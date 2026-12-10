# Pretrained checkpoints

All five models use pretrained weights. The project runs inference and
training-free depth refinement. See [Setup](../docs/setup.md) for environments
and inference and evaluation commands. Run the download commands from the
project root after cloning the checkouts listed there. Keep weight files and
Torch caches outside Git.

| Model | Official implementation and recorded code revision | Weight source |
| --- | --- | --- |
| Depth Anything V2-Small | [Depth Anything V2 at `a561b849`](https://github.com/DepthAnything/Depth-Anything-V2/commit/a561b849ebae10a6f5ef49e26c83cbbcd36c71bf) | [Official `depth_anything_v2_vits.pth`](https://huggingface.co/depth-anything/Depth-Anything-V2-Small/blob/main/depth_anything_v2_vits.pth) |
| Video Depth Anything-Small | [Video Depth Anything at `4f5ae231`](https://github.com/DepthAnything/Video-Depth-Anything/commit/4f5ae23172ba60fd7bc11ef671cca678842c7072) | [Official relative-depth `video_depth_anything_vits.pth`](https://huggingface.co/depth-anything/Video-Depth-Anything-Small/blob/main/video_depth_anything_vits.pth) |
| UniDepthV2 ViT-S | [UniDepth at `8d8cfe4c`](https://github.com/lpiccinelli-eth/UniDepth/commit/8d8cfe4c7ee15297099983607febf0d4f32eb3d6) for the recovered CPU test record and the documented development environment | [Official `lpiccinelli/unidepth-v2-vits14`](https://huggingface.co/lpiccinelli/unidepth-v2-vits14), containing `config.json` and `model.safetensors` |
| Depth Pro 2-H+ | [Depth Pro 2 at `aa389cbb`](https://github.com/apple-aiml-research/ml-depth-pro-2/commit/aa389cbb0b74341664ed663a0966c859905cd6c0) for Sintel and the earlier retained course run. The original Table 4 runtime did not record its Apple source commit. | [H+ model](https://ml-site.cdn-apple.com/models/depth-pro-2/depthpro2-h-eivtm5w7m5.pt) and [shared field-of-view estimator](https://ml-site.cdn-apple.com/models/depth-pro-2/depthpro2-fov-ew55zg4kq7.pt) |
| RAFT-Small | [TorchVision](https://github.com/pytorch/vision). The Sintel wheel `0.20.1+cu121` reports [`3ac97aa9`](https://github.com/pytorch/vision/commit/3ac97aa9120137381ed1060f37237e44485ac2aa). The earlier course wheel `0.16.2+cu118` reports [`c6f39778`](https://github.com/pytorch/vision/commit/c6f39778e636ec40a69bdbc74386818c57a65af3). The original Table 4 record identifies TorchVision `0.24.1+cu126`; its wheel Git revision was not archived. | [Official `Raft_Small_Weights.C_T_V2`](https://download.pytorch.org/models/raft_small_C_T_V2-01064c6d.pth), the recorded default weight for these runs |

Code commits and weight revisions are separate. The run records identify
weight files by name and, where available, by SHA-256. They do not pin a
Hugging Face repository commit. Verify the downloaded content before using it.

## Download to the loader paths

Run the relevant lines for the models you need. The course wrappers resolve
weights inside their corresponding upstream checkout. The NYU CPU config
reads the local UniDepth directory below. The TorchVision loader resolves
its cached file through `TORCH_HOME`.

```bash
mkdir -p external/Depth-Anything-V2/checkpoints \
  external/Video-Depth-Anything/checkpoints \
  external/ml-depth-pro-2/checkpoints \
  checkpoints/unidepth-v2-vits14

curl -fL --retry 3 -o external/Depth-Anything-V2/checkpoints/depth_anything_v2_vits.pth \
  https://huggingface.co/depth-anything/Depth-Anything-V2-Small/resolve/main/depth_anything_v2_vits.pth
curl -fL --retry 3 -o external/Video-Depth-Anything/checkpoints/video_depth_anything_vits.pth \
  https://huggingface.co/depth-anything/Video-Depth-Anything-Small/resolve/main/video_depth_anything_vits.pth

for file in config.json model.safetensors; do
  curl -fL --retry 3 -o "checkpoints/unidepth-v2-vits14/$file" \
    "https://huggingface.co/lpiccinelli/unidepth-v2-vits14/resolve/main/$file"
done

for file in depthpro2-h-eivtm5w7m5.pt depthpro2-fov-ew55zg4kq7.pt; do
  curl -fL --retry 3 -o "external/ml-depth-pro-2/checkpoints/$file" \
    "https://ml-site.cdn-apple.com/models/depth-pro-2/$file"
done

export TORCH_HOME="$PWD/checkpoints/torch"
mkdir -p "$TORCH_HOME/hub/checkpoints"
curl -fL --retry 3 -o "$TORCH_HOME/hub/checkpoints/raft_small_C_T_V2-01064c6d.pth" \
  https://download.pytorch.org/models/raft_small_C_T_V2-01064c6d.pth
```

Export the same `TORCH_HOME` whenever you invoke the RAFT script. The
archived server run used the normal user Torch cache. The project-local
cache above is a portable location for the identical filename.

## Verify the downloads

Use `sha256sum <file>` on Linux or `shasum -a 256 <file>` on macOS.
Compare against the references below before using the files.

| File | SHA-256 | Reference |
| --- | --- | --- |
| `depth_anything_v2_vits.pth` | `715fade13be8f229f8a70cc02066f656f2423a59effd0579197bbf57860e1378` | Course inference metadata and official file |
| `video_depth_anything_vits.pth` | `13379300b739e659f076a59d52e9801bd8d38c541a7e71f73bbca4dcfb013609` | Course inference metadata and official file |
| UniDepth `config.json` | `ecc1f898690debe387d10329cca5d9d66a0a447ce83c3a2a7ae3673c7ce43cfe` | Archived CPU test input |
| UniDepth `model.safetensors` | `93705cb3295dd7476b44911b8a55f5215bf74e8d5eccd27cecdb1b338270a648` | Archived CPU test input and official file |
| `depthpro2-h-eivtm5w7m5.pt` | `ae39cfb7b08539f84db4a1e550761716adffb570d5c9ac3aa43a84a818340a2a` | Final Sintel run |
| `depthpro2-fov-ew55zg4kq7.pt` | `37fd480f30883879bfed412716fc26e6f5fdd1dbc22fe7a3e37fa659a0a817c4` | Final Sintel run |
| `raft_small_C_T_V2-01064c6d.pth` | `01064c6dba73b0fc9fc8edf772248560a00a3acfd62ac6677e9eeebad9680e27` | Surviving shared server cache, matching the weight name in the runtime records |

The archived UniDepth development summary does not include a separate
weight fingerprint. The hashes above for UniDepth describe the recovered
CPU test inputs. The RAFT run metadata recorded the weight enum, while the
full hash comes from the preserved cache.

Evidence for the checksums and source revisions is in the
[course VDA record](../assets/results/video_depth_anything_runtime.json),
[NYU CPU test record](../experiments/nyu/source/nyu_test654_cpu_r3_v1/README.md),
[original Table 4 run record](../experiments/course_video/source/hplus_course_rollercoaster_20261210/README.md)
and [final Sintel run record](../experiments/sintel/same_layer/results/same_layer_warp_sintel23.json).
