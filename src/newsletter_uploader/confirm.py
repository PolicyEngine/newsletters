"""The question every command asks before it changes anything in Mailchimp.

Only "yes" typed at a terminal counts. No option answers it, and piped input
such as ``echo yes |`` doesn't either. A program that imitates a terminal could
still answer it: this can't tell such a program from a person.

Standard library only: the files in ``scripts/`` import this module without
the package being installed.
"""

import argparse
import sys
from typing import List, Optional

NO_TERMINAL = (
    "Nothing was changed. This command asks a person before it changes anything, "
    "so a person has to run it in their own terminal and answer there."
)
NO_YES_OPTION = (
    "--yes no longer exists, and nothing was changed. Use --dry-run to see the "
    "counts. To make the change, a person runs the command without options in "
    "their own terminal and answers the question."
)


def at_terminal() -> bool:
    """Whether a person can see the question and type the answer."""
    return all(s is not None and s.isatty() for s in (sys.stdin, sys.stdout))


def person_says_yes(question: str) -> bool:
    """Ask at the terminal. Anything but a typed "yes" is a no."""
    if not at_terminal():
        print(NO_TERMINAL)
        return False
    print(f"{question} (yes/no): ", end="", flush=True)
    try:
        answer = input()
    except (EOFError, KeyboardInterrupt):
        print()
        answer = ""
    if answer.strip().lower() == "yes":
        return True
    print("Nothing was changed.")
    return False


def parse_dry_run(description: str, argv: Optional[List[str]] = None) -> bool:
    """Read a script's options: only --dry-run exists, and --yes is refused."""
    argv = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(description=description, allow_abbrev=False)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show counts only and change nothing",
    )
    if any(arg.split("=")[0] in ("--yes", "-y") for arg in argv):
        parser.error(NO_YES_OPTION)
    return parser.parse_args(argv).dry_run
