"""`uv run day -v`: show whole tracebacks instead of the shortened ones.

aocd runs the solution in its own process, so the flag travels as an
environment variable.
"""

import os

VERBOSE_ENV = "AOCTOOLS_VERBOSE"


def turn_on() -> None:
    os.environ[VERBOSE_ENV] = "1"


def is_on() -> bool:
    return os.environ.get(VERBOSE_ENV) == "1"
