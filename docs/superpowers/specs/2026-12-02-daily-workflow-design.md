# Daily workflow and repo layout

## Why

Starting a day in 2025 meant copying template files and doing setup before any
real work. The goal for 2026: one command that sets up the day the first time
and runs it every time after, with aocd doing the fetching, example checks and
submission.

## Goals

- One command, `uv run day`, with no subcommands. It works out what to do from
  whether today's file exists.
- Run against aocd's scraped examples with `--test`.
- Submit by default when running on real input, as aocd's runner already does.
- `from utils... import ...` works from any day file without `PYTHONPATH`.
- Every year follows the same file naming.

## Non-goals

- Rewriting old solutions (2015 to 2024) to the new function shape.
- Building our own example scraper, submission logic or answer cache. aocd owns
  those.

## Anti-goals

- A daily ritual of copying files or editing config before solving.
- Tooling heavy enough that maintaining it becomes its own hobby.

## Approaches considered

1. Custom Python command that handles scaffolding, tests, run and submit itself.
   Covers everything, but duplicates what aocd already does.
2. A justfile wrapping uv and pytest. Less code, but needs `just` everywhere and
   brings back the Windows/Linux shell split that `run.sh` had.
3. aocd's runner plugin plus a thin wrapper. Picked: Dan wants to lean on aocd.
   aocd has no scaffolding, so the wrapper adds that and supplies today's date.

## Design

Day files live at `YYYY/dayNN.py` (zero padded). A 2026 day file defines
`part_a(data: str)` and `part_b(data: str)`. A part that returns `None` is
treated as unsolved and skipped. An optional `EXAMPLES` list in the file
overrides aocd's scraped examples, for days where the scraper picks the wrong
block (2025 day 9 is a known case).

The `day` command, registered as a script in `pyproject.toml`:

```
uv run day            # no file: create YYYY/dayNN.py from a stub, print the puzzle URL
                      # file exists: run on real input, print and submit answers
uv run day --test     # same, but against the examples (creates the file if missing)
uv run day --no-submit
uv run day 5          # another day; -y/--year picks another year
```

Year and day default to today's date. Running on real input goes through
aocd's runner via an `adventofcode.user` plugin entry point that imports
`YYYY/dayNN.py` and calls `part_a`/`part_b`. Submission is aocd's, including
its refusal to resend an answer it already knows is wrong.

The repo becomes an installable package (editable via uv) so `utils` imports
resolve. `rich` and `aocd-example-parser` are added as dependencies for
example support.

## Clean-up

- Remove `run.sh`, `solve.py`, `setup.py`, `requirements.txt`, `_template/`
  and the Windows interpreter path in `.vscode/settings.json`.
- Rename old years' files to `YYYY/dayNN.py`. Folder-per-day years (2022 to
  2024) collapse to one file per day; their `test_solution.py` files are
  dropped or kept alongside, builder's call based on what still runs.
- Convert 2025 to `part_a`/`part_b` and remove its inline `submit()` calls.
- Stop tracking the committed 2021/2022 puzzle inputs and gitignore input
  files. They remain in git history.

## Left to the builder

- Stub file contents.
- How `--test` reports results (pass/fail per example, expected vs got).
- Whether `--test` calls aocd's runner with `-e` or checks examples directly,
  given the `EXAMPLES` override.
- How the old years' tests are handled after the rename.
