"""Tests for the question asked before anything changes in Mailchimp."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
ASK = (
    "import sys; from newsletter_uploader.confirm import person_says_yes; "
    "sys.exit(0 if person_says_yes('Go on?') else 1)"
)


def run_ask(**kwargs):
    """Ask the question in a real process."""
    env = {**os.environ, "PYTHONPATH": str(SRC)}
    return subprocess.run([sys.executable, "-c", ASK], env=env, timeout=60, **kwargs)


@pytest.mark.parametrize("piped", ["yes\n", "yes\nyes\n", ""])
def test_piped_input_is_never_a_yes(piped):
    """``echo yes |`` and an empty input both count as a no."""
    result = run_ask(input=piped, capture_output=True, text=True)
    assert result.returncode == 1
    assert "Nothing was changed" in result.stdout
    assert "Go on?" not in result.stdout


@pytest.mark.skipif(sys.platform == "win32", reason="needs a pseudo-terminal")
@pytest.mark.parametrize(
    "typed, code",
    [("yes\n", 0), ("YES\n", 0), ("y\n", 1), ("no\n", 1), ("\n", 1), ("\x04", 1)],
)
def test_only_a_typed_yes_at_a_terminal_counts(typed, code):
    """At a terminal, "yes" goes on; anything else, or end of input, doesn't."""
    person, terminal = os.openpty()
    try:
        os.set_blocking(person, False)  # Fail, rather than hang, on no output
        os.write(person, typed.encode())
        result = run_ask(stdin=terminal, stdout=terminal)
        shown = os.read(person, 4096).decode()
    finally:
        os.close(person)
        os.close(terminal)
    assert result.returncode == code
    assert "Go on? (yes/no)" in shown
