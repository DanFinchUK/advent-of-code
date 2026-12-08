# advent-of-code

My solutions to https://adventofcode.com/, plus a small `day` command that
handles the daily setup.

## Setup

Install [uv](https://docs.astral.sh/uv/), then put your session cookie in
`~/.config/aocd/token` (aocd's docs explain how to find it). That's all;
`uv run` builds the environment on first use.

To have Black format staged Python files on every commit, run
`uv run pre-commit install` once per clone.

## Daily use

```
uv run day              # first run: creates YYYY/dayNN.py for today
                        # after that: runs it on your input and submits
uv run day --test       # runs it against the puzzle's examples instead
uv run day --no-submit  # runs on your input without submitting
uv run day 5 -y 2025    # any other day or year
uv run day -v           # whole tracebacks when a part fails
```

In VS Code, Ctrl+Shift+B runs `day --test`. The other two runs are under
"Tasks: Run Task", and the Run and Debug panel has `--test` and
`--no-submit` configs that stop at breakpoints in the day file. aocd kills a
real-input run after 60 seconds, so a long pause there ends the run; debug
with `--test` when you can.

When a part raises, a real run shows only a one-line summary of the error and
`--test` shows the last three frames. Add `-v` to either to get the whole
traceback.

A day file defines `part_a(data)` and `part_b(data)`. Return `None` from a
part you haven't solved yet and it's skipped, both in tests and when
submitting. aocd won't resubmit an answer it already knows is wrong.

aocd scrapes the examples and their answers from the puzzle page. When it
picks the wrong block, put the right one in the day file:

```python
from aocd.examples import Example

EXAMPLES = [Example(input_data="""...""", answer_a="3", answer_b="6")]
```

To keep the scraped examples and add your own after them (a hand-made case
for part b, say), use `EXTRA_EXAMPLES` instead. It also works alongside
`EXAMPLES`.

The parser behind this gets new releases every few days in December, so the
first `--test` of each December day upgrades it. If that changes `uv.lock`,
commit it with the day's solution.

Some puzzles use a smaller setting for the example (10 steps instead of 1000,
say). aocd passes that as `aocd.extra`, and `--test` lists it at the top for
any example that has one. Read it inside the part function,
for example `aocd.extra.get("steps", 1000)`.

Shared helpers live in `utils/` and import from anywhere:
`from utils.grid import Position`.

## Layout

Every year uses `YYYY/dayNN.py`. Years before 2025 use the older styles
(a `Day` class with `run_step_1`/`run_step_2`, or plain scripts), and the
ones with a `Day` class still run through `uv run day`. Their tests sit next
to them as `test_dayNN.py`; run everything with `uv run pytest`.

The tooling is in `aoctools/` with its tests in `tests/`.

Puzzle inputs aren't committed. aocd caches them under `~/.config/aocd`.
