import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


class RepositoryLayoutTests(unittest.TestCase):
    def test_public_entry_points_are_present(self) -> None:
        expected = {
            "run_middlebury.py",
            "run_nyu.py",
            "run_course_video.py",
            "run_sintel.py",
            "evaluate_sintel.py",
        }
        available = {path.name for path in (ROOT / "scripts").glob("*.py")}
        self.assertTrue(expected <= available)

    def test_reviewed_configs_are_mappings(self) -> None:
        for name in (
            "middlebury.yaml",
            "nyu_unidepth.yaml",
            "course_video.yaml",
            "sintel_same_layer.yaml",
        ):
            with self.subTest(name=name):
                with (ROOT / "configs" / name).open(encoding="utf-8") as stream:
                    self.assertIsInstance(yaml.safe_load(stream), dict)

    def test_core_documentation_is_present(self) -> None:
        for name in ("setup.md", "datasets.md", "evaluation_protocol.md", "limitations.md"):
            with self.subTest(name=name):
                self.assertTrue((ROOT / "docs" / name).is_file())


if __name__ == "__main__":
    unittest.main()
