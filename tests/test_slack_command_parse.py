import unittest

from packages.shared.slack_command import parse_command_text


class SlackCommandParseTest(unittest.TestCase):
    def test_structured_command(self) -> None:
        parsed = parse_command_text("create high apps/api 署名検証付きで実装")
        self.assertEqual(parsed.action, "create")
        self.assertEqual(parsed.priority, "high")
        self.assertEqual(parsed.target_paths, ["apps/api"])

    def test_natural_language(self) -> None:
        parsed = parse_command_text("監査ログ一覧UIを改善。優先度normal apps/web")
        self.assertEqual(parsed.action, "update")
        self.assertEqual(parsed.priority, "normal")
        self.assertIn("apps/web", parsed.target_paths)


if __name__ == "__main__":
    unittest.main()
