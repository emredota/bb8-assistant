"""All of BB8's abilities."""
import statistics
from datetime import datetime
from pathlib import Path

from .analysis import analyze, backtest, load_prices, numbers
from .calculator import calculate
from .integrity import sha256_file
from .registry import COMMANDS, command


@command("help", "help", "show this list")
def show_help(store, argument):
    return "\n".join(f"  {c.usage:<24}{c.description}" for c in COMMANDS.values()) \
        + "\n  exit                    quit"


@command("time", "time", "current date and time")
def show_time(store, argument):
    return datetime.now().strftime("%Y-%m-%d %H:%M")


@command("add", "add [!1-3] <task>", "add a task, !1 is most urgent")
def add_task(store, argument):
    priority = 2
    first, _, rest = argument.partition(" ")
    if first in ("!1", "!2", "!3"):
        priority, argument = int(first[1]), rest.strip()
    if not argument:
        raise ValueError("write the task, like: add !1 study calculus")
    return f"Added task #{store.add_task(argument, priority)}"


@command("list", "list", "open tasks, urgent first")
def list_tasks(store, argument):
    tasks = store.open_tasks()
    if not tasks:
        return "Nothing to do, sir"
    return "\n".join(f"#{i} [!{priority}] {title}" for i, title, priority in tasks)


@command("done", "done <id>", "finish a task")
def finish_task(store, argument):
    if not argument.isdecimal() or len(argument) > 9 or not store.finish_task(int(argument)):
        raise ValueError("no open task with that number")
    return f"Finished task #{argument}"


@command("calc", "calc <expression>", "safe calculator")
def run_calc(store, argument):
    return str(calculate(argument))


def _file(argument):
    if not argument:
        raise ValueError("give a file name")
    return Path(argument).expanduser().resolve()


@command("track", "track <file>", "remember a file's fingerprint")
def track_file(store, argument):
    path = _file(argument)
    store.save_hash(str(path), sha256_file(path))
    return f"Tracking {path.name}"


@command("verify", "verify <file>", "check if a tracked file changed")
def verify_file(store, argument):
    path = _file(argument)
    saved = store.get_hash(str(path))
    if saved is None:
        return "Not tracked yet. Use: track <file>"
    if sha256_file(path) == saved:
        return f"OK: {path.name} is unchanged"
    return f"WARNING: {path.name} has CHANGED"


@command("stats", "stats <file> <column>", "summary of one CSV column")
def run_stats(store, argument):
    name, _, column = argument.rpartition(" ")
    if not name:
        raise ValueError("use: stats <file> <column>")
    values = numbers(_file(name), column)
    return (f"count {len(values)}, mean {statistics.fmean(values):.2f}, "
            f"median {statistics.median(values):.2f}, "
            f"min {min(values):.2f}, max {max(values):.2f}")


@command("analyze", "analyze <file>", "trend and risk of a price history")
def run_analyze(store, argument):
    r = analyze(load_prices(_file(argument)))
    return "\n".join([
        f"Total return:  {r['total_return']:+.1%}",
        f"Volatility:    {r['volatility']:.1%} per year",
        f"Worst fall:    {r['drawdown']:.1%}",
        f"Trend:         {r['trend']} (price {r['last']:.2f}, "
        f"50d {r['short']:.2f}, 200d {r['long']:.2f})",
        "This describes the past. It is not advice to buy or sell.",
    ])


@command("backtest", "backtest <file>", "test the 50/200 day rule")
def run_backtest(store, argument):
    r = backtest(load_prices(_file(argument)))
    return "\n".join([
        f"Rule:          {r['strategy_return']:+.1%}, worst fall {r['strategy_drawdown']:.1%}",
        f"Buy and hold:  {r['hold_return']:+.1%}, worst fall {r['hold_drawdown']:.1%}",
        "One past period proves nothing about the future. Taxes are ignored.",
    ])
