import unittest

from rollout import APPROVED, OLD, discrepancies


class RolloutTests(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(discrepancies({"worker-1": APPROVED, "worker-2": APPROVED}), [])

    def test_partial(self):
        result = discrepancies({"worker-1": APPROVED, "worker-2": OLD})
        self.assertEqual(result, ["worker-2: digest mismatch"])

    def test_empty(self):
        self.assertEqual(discrepancies({}), ["worker-1: missing", "worker-2: missing"])

    def test_unexpected(self):
        result = discrepancies({"worker-1": APPROVED, "worker-3": APPROVED})
        self.assertEqual(result, ["worker-2: missing", "worker-3: unexpected"])
