#!/usr/bin/env python3
"""Recompute Table 4 diagnostics for cached course-video H+ predictions."""

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np


METHODS = ('original', 'boundary_gate', 'same_layer')
SOURCE_SHA256 = '7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8'
SHAPE = (70, 540, 960)
FPS = 24


def motion_diagnostic(stacks, grayscale, span):
    """Use RGB-only Farneback to evaluate all variants on identical pixels."""
    height, width = grayscale[0].shape
    y, x = np.indices((height, width), dtype=np.float32)
    small = {
        method: [cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA) for frame in stack]
        for method, stack in stacks.items()
    }
    records = []
    for i, (first, second) in enumerate(zip(grayscale, grayscale[1:])):
        forward = cv2.calcOpticalFlowFarneback(first, second, None, 0.5, 4, 21, 4, 5, 1.2, 0)
        backward = cv2.calcOpticalFlowFarneback(second, first, None, 0.5, 4, 21, 4, 5, 1.2, 0)
        new_x, new_y = x + forward[..., 0], y + forward[..., 1]
        inside = (new_x >= 1) & (new_x < width - 1) & (new_y >= 1) & (new_y < height - 1)
        cycle_error = np.linalg.norm(forward + cv2.remap(backward, new_x, new_y, cv2.INTER_LINEAR), axis=2)
        intensity_error = np.abs(first - cv2.remap(second.astype(np.float32), new_x, new_y, cv2.INTER_LINEAR))
        valid = inside & (cycle_error <= 1) & (intensity_error <= 20)
        assert valid.any(), i
        scores = {}
        for method, frames in small.items():
            residual = np.abs(cv2.remap(frames[i + 1], new_x, new_y, cv2.INTER_LINEAR) - frames[i])
            scores[method] = float(residual[valid].mean() / span * 100)
        records.append({'transition_zero_indexed': [i, i + 1], 'valid_fraction': float(valid.mean()), 'scores': scores})
    mean = {method: float(np.mean([row['scores'][method] for row in records])) for method in METHODS}
    return {
        'resolution': [width, height],
        'flow': 'Farneback from RGB, forward and reverse, independent of the fusion RAFT fields',
        'mask': 'In frame, RGB luma error <= 20/255, forward-backward error <= 1 pixel at 480x270',
        'units': 'Mean absolute motion-aligned inverse-depth change in percent of shared display span',
        'mean_valid_fraction': float(np.mean([row['valid_fraction'] for row in records])),
        'mean': mean,
        'reduction_vs_original_percent': {m: (1 - mean[m] / mean['original']) * 100 for m in METHODS[1:]},
        'transitions': records,
    }


def edge_retention(stacks):
    """Measure gradient strength on a fixed mask from original H+ only."""
    def gradient(frame):
        return cv2.magnitude(cv2.Sobel(frame, cv2.CV_32F, 1, 0), cv2.Sobel(frame, cv2.CV_32F, 0, 1))

    strengths = {m: [] for m in METHODS}
    for i, frame in enumerate(stacks['original']):
        original = gradient(frame)
        mask = original >= np.percentile(original, 90)
        reference = float(original[mask].mean())
        assert reference > 0
        strengths['original'].append(100.0)
        for method in METHODS[1:]:
            strengths[method].append(float(gradient(stacks[method][i])[mask].mean()) / reference * 100)
    return {
        'units': 'Percent of original H+ Sobel gradient magnitude on its strongest 10% per frame, averaged across frames',
        'mean': {m: float(np.mean(values)) for m, values in strengths.items()},
    }


def read_clip(video):
    if hashlib.sha256(video.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError('Use the exact course clip identified by SOURCE_SHA256')
    capture = cv2.VideoCapture(str(video))
    grayscale = []
    try:
        if not capture.isOpened() or abs(capture.get(cv2.CAP_PROP_FPS) - FPS) >= 0.001:
            raise ValueError('Expected the 24 fps course clip')
        for index in range(SHAPE[0]):
            ok, frame = capture.read()
            if not ok or frame.shape != (*SHAPE[1:], 3):
                raise ValueError(f'Unexpected decoded frame {index}')
            resized = cv2.resize(frame, (480, 270), interpolation=cv2.INTER_AREA)
            grayscale.append(cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY))
        if capture.read()[0]:
            raise ValueError('Expected exactly 70 source frames')
    finally:
        capture.release()
    return grayscale


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video', required=True, type=Path)
    parser.add_argument('--original', required=True, type=Path, help='Original H+ inverse-depth NPZ with a depths field')
    parser.add_argument('--boundary-gate', required=True, type=Path, help='Boundary gate inverse-depth NPY')
    parser.add_argument('--same-layer', required=True, type=Path, help='Same-layer inverse-depth NPY')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    cv2.setNumThreads(2)
    with np.load(args.original, allow_pickle=False) as data:
        original = data['depths']
    stacks = {
        'original': original,
        'boundary_gate': np.load(args.boundary_gate, allow_pickle=False, mmap_mode='r'),
        'same_layer': np.load(args.same_layer, allow_pickle=False, mmap_mode='r'),
    }
    for name, stack in stacks.items():
        if stack.shape != SHAPE or stack.dtype != np.float32:
            parser.error(f'{name} must be a float32 inverse-depth stack with shape {SHAPE}')
        if not np.isfinite(stack).all() or np.any(stack < 0) or np.any(np.ptp(stack, axis=(1, 2)) <= 0):
            parser.error(f'{name} contains invalid or constant predictions')
    sample = original[:, ::2, ::2]
    low, high = np.percentile(sample[sample > 0], (2, 98))
    if not high > low:
        parser.error('Expected a positive original H+ normalization span')
    result = {
        'source_sha256': SOURCE_SHA256,
        'source_dimensions_t_h_w': SHAPE,
        'fps': FPS,
        'display_range': [float(low), float(high)],
        'temporal_diagnostic': motion_diagnostic(stacks, read_clip(args.video), high - low),
        'edge_strength_diagnostic': edge_retention(stacks),
        'software_versions': {'opencv': cv2.__version__, 'numpy': np.__version__},
    }
    with args.output.open('x', encoding='utf-8') as output:
        json.dump(result, output, indent=2, allow_nan=False)
        output.write('\n')


if __name__ == '__main__':
    main()
