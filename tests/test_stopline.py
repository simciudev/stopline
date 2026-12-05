import json
import tempfile
import unittest

from stopline import Budget, BudgetExceeded


def read_log(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.log_dir = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_below_limit_completes_and_counts(self):
        b = Budget(max_tool_calls=3, max_tokens=1000, log_dir=self.log_dir)
        b.record_tool_call("a")
        b.record_tool_call("b")
        b.record_tokens(100, 50)
        b.finish()
        self.assertEqual(b.tool_calls, 2)
        self.assertEqual(b.tokens, 150)
        self.assertEqual(read_log(b.log_path)[-1]["event"], "finished")

    def test_tool_call_limit_stops_exactly_at_max_plus_one(self):
        b = Budget(max_tool_calls=2, max_tokens=1000, log_dir=self.log_dir)
        b.record_tool_call("a")
        b.record_tool_call("b")
        with self.assertRaises(BudgetExceeded):
            b.record_tool_call("c")
        self.assertEqual(b.tool_calls, 2)

    def test_token_limit_rejects_overspend_without_adding(self):
        b = Budget(max_tool_calls=10, max_tokens=100, log_dir=self.log_dir)
        b.record_tokens(60, 30)
        with self.assertRaises(BudgetExceeded):
            b.record_tokens(20, 0)
        self.assertEqual(b.tokens, 90)

    def test_log_is_valid_jsonl_and_ends_with_exceeded(self):
        b = Budget(max_tool_calls=1, max_tokens=1000, log_dir=self.log_dir)
        b.record_tool_call("a")
        with self.assertRaises(BudgetExceeded):
            b.record_tool_call("b")
        entries = read_log(b.log_path)
        self.assertEqual([e["event"] for e in entries], ["tool_call", "exceeded"])
        self.assertEqual(entries[-1]["tool"], "b")
        self.assertTrue(all(e["run_id"] == b.run_id for e in entries))


if __name__ == "__main__":
    unittest.main()
