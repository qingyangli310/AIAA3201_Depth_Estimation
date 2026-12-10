import unittest

import numpy as np

from aiaa3201.advanced_temporal_fusion import AdvancedFusionConfig, neighbor_candidate
from aiaa3201.temporal_fusion import FusionConfig


class FusionRegressionTests(unittest.TestCase):
    def test_motion_penalty_is_applied_before_clamping(self):
        gray = np.zeros((4, 16), dtype=np.uint8)
        depth = np.ones_like(gray, dtype=np.float32)
        flow = np.zeros((*gray.shape, 2), dtype=np.float32)
        flow[..., 0] = 10
        _, _, diagnostics = neighbor_candidate(
            gray, gray, depth, depth, flow, -flow, 1.0, FusionConfig(),
            AdvancedFusionConfig(
                scale_shift=False, boundary_protection=False, motion_scale_pixels=1,
            ), 1,
        )
        self.assertTrue(diagnostics["reliable"][1, 0])
        self.assertEqual(diagnostics["confidence"][1, 0], np.exp(np.float32(-30)))
