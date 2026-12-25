import tempfile
import unittest
from pathlib import Path

from bb8.analysis import analyze, backtest, max_drawdown, numbers


class AnalysisTests(unittest.TestCase):
    def test_drawdown(self):
        self.assertAlmostEqual(max_drawdown([100, 120, 60, 90]), -0.5)

    def test_rising_prices(self):
        prices = [100 + i for i in range(300)]
        self.assertEqual(analyze(prices)["trend"], "up")
        self.assertGreater(backtest(prices)["strategy_return"], 0)

    def test_backtest_does_not_see_the_future(self):
        # a jump on the last day must not cause a buy before it
        prices = [100.0] * 250 + [200.0]
        self.assertEqual(backtest(prices)["strategy_return"], 0)

    def test_semicolon_csv_with_decimal_comma(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sales.csv"
            path.write_text("item;price\nsoup;12,50\nbread;3,50\n", encoding="utf-8")
            self.assertEqual(numbers(path, "price"), [12.5, 3.5])
            with self.assertRaises(ValueError):
                numbers(path, "missing")


if __name__ == "__main__":
    unittest.main()
