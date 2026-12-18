"""Offline tests for sizing, fixture arithmetic and the job definition."""
import unittest
from collections import Counter
from pathlib import Path

import yaml

from size import estimate


class Lab(unittest.TestCase):
    def test_stage(self):
        self.assertEqual(estimate(800, 200, 50, 8), (400, 1, 200, 4000))
        self.assertEqual(estimate(800, 3200, 25, 8), (200, 16, 0, 250))
        self.assertEqual(estimate(1, 9, 2, 4)[:3], (8, 2, 7))
        with self.assertRaises(ValueError):
            estimate(1, 0, 2, 4)

    def test_window(self):
        for hot, largest, total in [(False, 100, 50500000),
                                    (True, 900010, 900010 * 900011 // 2 + 9999 * 55)]:
            groups = Counter(0 if hot and i < 900000 else i % 10000
                             for i in range(1000000))
            self.assertEqual(max(groups.values()), largest)
            self.assertEqual(sum(n * (n + 1) // 2 for n in groups.values()), total)

    def test_job(self):
        root = Path(__file__).parent
        doc = yaml.safe_load((root / "databricks.yml").read_text())
        job = doc["resources"]["jobs"]["shuffle_lab"]
        cluster, = job["job_clusters"]
        task, = job["tasks"]
        self.assertEqual(cluster["job_cluster_key"], task["job_cluster_key"])
        config = cluster["new_cluster"]
        self.assertEqual(config["num_workers"], 2)
        self.assertNotIn("autoscale", config)
        path = root / task["notebook_task"]["notebook_path"]
        compile(path.read_text(), str(path), "exec")


if __name__ == "__main__":
    unittest.main()
