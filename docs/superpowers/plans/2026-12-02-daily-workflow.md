# Daily Workflow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One `uv run day` command that creates today's solution file the first time and runs (or tests, or submits) it after that, using aocd for data, examples and submission.

**Architecture:** A small `aoctools` package holds path rules, a file loader, the stub writer, an aocd runner plugin and the CLI. Real-input runs go through `aocd.runner.run_for`; `--test` checks examples itself so a day file can override aocd's scraped examples. The repo becomes an editable install so `utils` and `aoctools` import from anywhere.

**Tech Stack:** Python 3.13, uv, setuptools, advent-of-code-data 2.1, aocd-example-parser, rich, pytest.

**Spec:** `docs/superpowers/specs/2026-12-02-daily-workflow-design.md`

## Global Constraints

- Day files live at `YYYY/dayNN.py`, zero padded.
- New-style day files define `part_a(data: str)` and `part_b(data: str)`; `None` means unsolved.
- Optional `EXAMPLES: list[aocd.examples.Example]` in a day file overrides scraped examples.
- `uv run day` submits by default; `--no-submit` disables it.
- No leading-underscore names in our code. Prose files: no em dashes, no bold-lead bullets.
- Commit and push after each task.

## Review Focus

- Running outside December with no day argument: clear error asking for a day, exit code 2.
- `part_b` not written yet (returns `None`): `--test` reports it as skipped, not failed; real run doesn't submit it.
- A day file that raises: `--test` shows the traceback summary and exits non-zero rather than crashing the CLI.
- aocd scraped no examples and the file has no `EXAMPLES`: say so and exit non-zero.
- Two years with the same day number loaded in one process (old tests): each gets its own module.

---

### Task 1: Package skeleton, paths and loader

**Files:**
- Modify: `pyproject.toml`
- Create: `aoctools/__init__.py`, `aoctools/paths.py`, `aoctools/loader.py`
- Test: `tests/test_paths.py`, `tests/test_loader.py`

**Interfaces:**
- Produces: `REPO_ROOT: Path`; `solution_path(year: int, day: int, root: Path = REPO_ROOT) -> Path`;
  `load_solution(year: int, day: int, root: Path = REPO_ROOT) -> ModuleType` (module name `aoc_{year}_day{day:02d}`, registered in `sys.modules`, fresh load each call).

- [ ] pyproject: setuptools build backend, `packages = ["aoctools", "utils"]`, deps add `aocd-example-parser`, `rich`, `frozendict`; dev group `pytest`; `[project.scripts] day = "aoctools.cli:main"`; `[project.entry-points."adventofcode.user"] repo = "aoctools.plugin:solve"`; pytest `addopts = "--import-mode=importlib"`. Remove `setup.py`.
- [ ] Tests: `solution_path(2026, 2, tmp) == tmp / "2026" / "day02.py"`; loading two files with the same day in different years yields distinct modules with their own attributes; `__name__` guard code does not run.
- [ ] Implement, `uv sync`, `uv run pytest tests` passes. Commit.

### Task 2: Stub writer and plugin

**Files:** Create `aoctools/scaffold.py`, `aoctools/plugin.py`; tests `tests/test_scaffold.py`, `tests/test_plugin.py`.

**Interfaces:**
- `create_day(year: int, day: int, root: Path = REPO_ROOT) -> Path` writes `STUB`, creates the year folder, raises `FileExistsError` if present.
- `parts(module) -> tuple[Callable[[str], object], Callable[[str], object]]`: `part_a`/`part_b` if defined, else adapts a `Day` class with `run_step_1`/`run_step_2` (2022 to 2024 style).
- `solve(year: int, day: int, data: str) -> tuple[object, object]` for aocd.

- [ ] Tests: stub is created and contains `def part_a(data: str)`; second call raises; `solve` on a new-style file returns both answers; on a `Day`-class file returns both step results; a part returning `None` comes back as `None`.
- [ ] Implement. Stub: imports nothing but typing, `part_a`/`part_b` returning `None`, commented `EXAMPLES` hint. Commit.

### Task 3: Example checking

**Files:** Create `aoctools/examples.py`; test `tests/test_examples.py`.

**Interfaces:**
- `examples_for(module, puzzle) -> list[Example]`: `module.EXAMPLES` if present, else `puzzle.examples`.
- `ExampleResult(index: int, part: str, expected: str | None, actual: object, error: str | None)` with `status -> "pass" | "fail" | "skip" | "error"`: skip when expected is `None` or actual is `None`.
- `check_examples(module, examples) -> list[ExampleResult]`; `report(results) -> int` prints one line per result (`example 1 part a: pass (3)`, `fail: expected 3, got 4`), returns count of fail+error.

- [ ] Tests for pass, fail, skip (None answer and None expected), error (part raises), and override precedence. Implement. Commit.

### Task 4: The `day` command

**Files:** Create `aoctools/cli.py`; test `tests/test_cli.py`.

**Interfaces:** `main(argv: list[str] | None = None) -> int`. Args: optional positional `day`, `-y/--year`, `--test`, `--no-submit`. Defaults from `datetime.now(aocd.utils.AOC_TZ)`; no day outside December is an argparse error.

- [ ] Tests (monkeypatch `REPO_ROOT` usage via a `root` seam and stub `run_for`/`Puzzle`): missing file is created and the puzzle URL printed, nothing run; existing file plus `--test` calls `check_examples`; existing file without flags calls `run_for(autosubmit=True)`; `--no-submit` passes `autosubmit=False`; December default picks today.
- [ ] Implement; real run calls `aocd.runner.run_for(plugs=["repo"], years=[y], days=[d], datasets=aocd.models._load_users(), autosubmit=...)`. Commit.

### Task 5: Convert 2025

**Files:** `2025/dayN.py` renamed to `2025/dayNN.py` and rewritten to `part_a`/`part_b`, no `submit()`.

- [ ] Per day: `uv run day N -y 2025 --no-submit` shows ✔ for both parts against aocd's known answers. Commit per batch.

### Task 6: Flatten old years, clean up

- [ ] `git mv` 2015 `N.py`, 2021/2022 `day_N.py`, 2022 to 2024 `N/solution.py` to `YYYY/dayNN.py`; tests to `YYYY/test_dayNN.py`. 2022 day 19: the folder version (later restart) becomes `day19.py`, the original `day19_v1.py`.
- [ ] Rewrite each old test's solution import to `load_solution(year, day)`; remove 2022 `__init__.py` files.
- [ ] Remove `run.sh`, `solve.py`, `requirements.txt`, `_template/`; untrack `2022/data/*.txt`; gitignore inputs; fix `.vscode/settings.json` to `.venv/bin/python`.
- [ ] README: how to use `uv run day`.
- [ ] `uv run pytest` runs; report old tests that fail on their own merits. Commit.

### Task 7: End to end

- [ ] `uv run day 1` (2026) creates `2026/day01.py`; `uv run day 1 --test` reports skips; `uv run day 1 -y 2025 --no-submit` shows ✔.
