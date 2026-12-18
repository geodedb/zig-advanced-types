"""Run with Python 3 and PyYAML to check the calibrated performance job."""

import unittest
from pathlib import Path

import yaml

# GitLab runners match when their tags contain every tag requested by the job.
DEDICATED = {"company", "dedicated", "docker", "linux", "x86"}
OVH = DEDICATED | {"local-nvme"}
CLOUD = DEDICATED | {"go-fast", "high-perf", "amd64"}


class RunnerSelection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).resolve().parents[1] / ".gitlab-ci.yml"
        # BaseLoader also accepts the GitLab-specific !reference tag.
        cls.job = yaml.load(source.read_text(), Loader=yaml.BaseLoader)["bench"]
        cls.tags = set(cls.job["tags"])

    def test_calibrated_runner_is_eligible(self):
        self.assertTrue(self.tags <= OVH)

    def test_shared_dedicated_tags_do_not_admit_cloud_runners(self):
        self.assertFalse(self.tags <= CLOUD)

    def test_gate_remains_required(self):
        self.assertTrue(DEDICATED <= self.tags)
        self.assertEqual(self.job.get("allow_failure", "false"), "false")


if __name__ == "__main__":
    unittest.main()
