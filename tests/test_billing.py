import unittest

from packages.shared.billing import PLAN_LIMITS, is_feature_available


class BillingTest(unittest.TestCase):
    def test_plan_limits_exist(self) -> None:
        self.assertGreater(PLAN_LIMITS["starter"].monthly_jobs, 0)
        self.assertGreater(PLAN_LIMITS["business"].max_users, PLAN_LIMITS["starter"].max_users)

    def test_past_due_blocks_execution(self) -> None:
        self.assertFalse(is_feature_available("past_due"))
        self.assertTrue(is_feature_available("active"))


if __name__ == "__main__":
    unittest.main()
