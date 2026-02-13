import unittest
from pathlib import Path

from scripts.run_parallel_lanes import run


class ParallelOrchestrationTest(unittest.TestCase):
    def test_parallel_lanes_produce_gate(self) -> None:
        run_id = "test-parallel"
        rc = run(run_id)
        self.assertEqual(rc, 0)
        summary = Path(__file__).resolve().parents[1] / "runs" / run_id / "summary.json"
        self.assertTrue(summary.exists())


if __name__ == "__main__":
    unittest.main()
