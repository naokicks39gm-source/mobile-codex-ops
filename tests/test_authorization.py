import unittest

from packages.shared.authz import can


class AuthorizationTest(unittest.TestCase):
    def test_role_permissions(self) -> None:
        self.assertTrue(can("owner", "tenant_manage"))
        self.assertTrue(can("admin", "task_execute"))
        self.assertFalse(can("member", "task_execute"))


if __name__ == "__main__":
    unittest.main()
