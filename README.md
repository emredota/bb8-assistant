# BB8 Assistant

A small offline assistant for the terminal, written in Python with the standard library only.

## Features
- Task list with priorities, stored in SQLite
- Safe calculator that parses expressions instead of using `eval`
- File integrity check with SHA-256
- Suggestions for mistyped commands
- CSV column statistics, price trend and risk analysis, and a simple backtest
- New commands plug in with one decorator

## Run
Requires Python 3.10 or newer.

    python3 -m bb8

Data is saved in `~/.bb8/bb8.db`. Set `BB8_HOME` to use another folder.

## Analyze data
Price files need `date` (YYYY-MM-DD) and `close` columns. `examples/fake_prices.csv` is randomly generated, not market data.

    analyze examples/fake_prices.csv
    backtest examples/fake_prices.csv
    stats examples/fake_prices.csv close

The results describe past data and are not investment advice.

## Test

    python3 -m unittest -v

## Add a command

```python
@command("date", "date", "today's date")
def show_date(store, argument):
    return datetime.now().strftime("%d.%m.%Y")
```

## Limits
- Commands are matched by name and a few fixed phrases; there is no AI.
- `verify` detects changes only as long as the database itself has not been altered.

## Ideas for later
- Let a language model choose which command to run

Built step by step with help from Claude (AI).
