"""Statistics for CSV data and price history. Describes the past, predicts nothing."""
import csv
import math
import statistics
from datetime import date
from pathlib import Path

SHORT, LONG = 50, 200      # moving average windows, in rows (trading days)
TRADING_DAYS = 252
COST = 0.001               # assumed 0.1 % cost each time we buy or sell


def read_rows(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    if not lines:
        raise ValueError("the file is empty")
    delimiter = ";" if ";" in lines[0] else ","
    reader = csv.DictReader(lines, delimiter=delimiter)
    rows = [{(k or "").strip().lower(): (v or "").strip()
             for k, v in row.items() if k is not None} for row in reader]
    if not rows:
        raise ValueError("the file has no data rows")
    return rows, delimiter


def numbers(path, column):
    rows, delimiter = read_rows(path)
    column = column.lower()
    if column not in rows[0]:
        raise ValueError(f"no column '{column}'. Columns: {', '.join(rows[0])}")
    values = []
    for row in rows:
        raw = row[column]
        if not raw:
            continue
        if delimiter == ";":            # Finnish style decimals: 12,50
            raw = raw.replace(",", ".")
        value = float(raw)
        if not math.isfinite(value):
            raise ValueError("the data contains a value that is not a finite number")
        values.append(value)
    if not values:
        raise ValueError("no numbers in that column")
    return values


def load_prices(path):
    """Read 'date' (YYYY-MM-DD) and 'close' columns, oldest first."""
    rows, delimiter = read_rows(path)
    if "date" not in rows[0] or "close" not in rows[0]:
        raise ValueError("the file needs 'date' and 'close' columns")
    data = []
    for row in rows:
        raw = row["close"]
        if delimiter == ";":
            raw = raw.replace(",", ".")
        price = float(raw)
        if not math.isfinite(price) or price <= 0:
            raise ValueError("prices must be positive numbers")
        data.append((date.fromisoformat(row["date"]), price))
    data.sort()
    if len(data) <= LONG:
        raise ValueError(f"need more than {LONG} days of prices")
    return [price for _, price in data]


def max_drawdown(values):
    """Largest fall from an earlier peak, as a negative fraction."""
    peak, worst = values[0], 0.0
    for value in values:
        peak = max(peak, value)
        worst = min(worst, value / peak - 1)
    return worst


def analyze(prices):
    returns = [b / a - 1 for a, b in zip(prices, prices[1:])]
    short = statistics.fmean(prices[-SHORT:])
    long = statistics.fmean(prices[-LONG:])
    last = prices[-1]
    if last > short > long:
        trend = "up"
    elif last < short < long:
        trend = "down"
    else:
        trend = "mixed"
    return {
        "total_return": last / prices[0] - 1,
        "volatility": statistics.stdev(returns) * math.sqrt(TRADING_DAYS),
        "drawdown": max_drawdown(prices),
        "last": last, "short": short, "long": long, "trend": trend,
    }


def backtest(prices):
    """Hold only while the 50 day average is above the 200 day average."""
    strategy, holding = [1.0], False
    for day in range(LONG, len(prices)):
        # decide with prices up to yesterday only, so we never peek at the future
        wanted = (statistics.fmean(prices[day - SHORT:day])
                  > statistics.fmean(prices[day - LONG:day]))
        value = strategy[-1]
        if wanted != holding:
            value *= 1 - COST
            holding = wanted
        if holding:
            value *= prices[day] / prices[day - 1]
        strategy.append(value)
    hold = prices[LONG - 1:]
    return {
        "strategy_return": strategy[-1] - 1,
        "strategy_drawdown": max_drawdown(strategy),
        "hold_return": hold[-1] / hold[0] - 1,
        "hold_drawdown": max_drawdown(hold),
    }
