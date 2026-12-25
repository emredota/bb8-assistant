import tempfile
import unittest
from pathlib import Path

from bb8 import commands  # noqa: F401
from bb8.calculator import calculate
from bb8.registry import dispatch
from bb8.storage import Store


class CalculatorTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(calculate("2 + 3 * 4"), 14)
        self.assertEqual(calculate("-(2 ** 3)"), -8)

    def test_rejects_code_and_huge_numbers(self):
        for bad in ("__import__('os')", "9**9**9", "1/0", "(10**100)**100", "hello"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                calculate(bad)


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)

    def test_tasks_sorted_by_priority_and_finished(self):
        dispatch("add wash car", self.store)
        dispatch("add !1 study", self.store)
        self.assertEqual(dispatch("list", self.store), "#2 [!1] study\n#1 [!2] wash car")
        dispatch("done 2", self.store)
        self.assertNotIn("study", dispatch("list", self.store))

    def test_sql_text_is_stored_as_plain_text(self):
        title = "x'); DROP TABLE tasks;--"
        dispatch(f"add {title}", self.store)
        self.assertEqual(self.store.open_tasks()[0][1], title)

    def test_detects_changed_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.txt"
            path.write_text("one")
            dispatch(f"track {path}", self.store)
            self.assertIn("unchanged", dispatch(f"verify {path}", self.store))
            path.write_text("two")
            self.assertIn("CHANGED", dispatch(f"verify {path}", self.store))

    def test_errors_and_suggestions(self):
        self.assertIn("Error", dispatch("track missing.txt", self.store))
        self.assertIn("Error", dispatch("done abc", self.store))
        self.assertIn("'list'", dispatch("lsit", self.store))


if __name__ == "__main__":
    unittest.main()
