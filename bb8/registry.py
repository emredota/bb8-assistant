"""Commands register themselves here, so adding one never changes the main loop."""
import difflib
from dataclasses import dataclass
from typing import Callable


@dataclass
class Command:
    name: str
    usage: str
    description: str
    run: Callable


COMMANDS: dict[str, Command] = {}


def command(name, usage, description):
    """Decorator that adds a function to COMMANDS."""
    def register(function):
        COMMANDS[name] = Command(name, usage, description, function)
        return function
    return register


# Simple sentences that map to a command (no AI, only exact phrases)
ALIASES = {
    "what time is it": "time",
    "what can you do": "help",
    "show my tasks": "list",
}


def dispatch(line, store):
    """Turn one line of input into a reply string."""
    line = line.strip()
    if not line:
        return ""
    line = ALIASES.get(line.lower().rstrip("?!. "), line)
    name, _, argument = line.partition(" ")
    name = name.lower()

    if name in COMMANDS:
        try:
            return COMMANDS[name].run(store, argument.strip())
        except (ValueError, OSError) as error:
            return f"Error: {error}"

    close = difflib.get_close_matches(name, COMMANDS, n=1)
    if close:
        return f"I don't understand. Did you mean '{close[0]}'?"
    return "I don't understand. Type 'help'."
