"""The terminal loop."""
import os
from pathlib import Path

from . import commands  # noqa: F401  (importing registers the commands)
from .registry import dispatch
from .storage import Store


def main():
    home = Path(os.environ.get("BB8_HOME", Path.home() / ".bb8"))
    home.mkdir(parents=True, exist_ok=True)
    store = Store(home / "bb8.db")
    print("BB8 ready sir. Type 'help' for commands, 'exit' to quit")

    try:
        while True:
            line = input("> ")
            if line.strip().lower() in ("exit", "stop"):
                break
            reply = dispatch(line, store)
            if reply:
                print(reply)
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        store.close()
    print("take care sir")
