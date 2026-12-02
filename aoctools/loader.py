"""Import a day's solution file by year and day.

Year folders such as ``2023`` are not valid package names, and every year has
a ``day05.py``, so files are loaded by path under a unique module name.
"""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from aoctools.paths import REPO_ROOT, solution_path


def load_solution(year: int, day: int, root: Path = REPO_ROOT) -> ModuleType:
    name = f"aoc_{year}_day{day:02d}"
    path = solution_path(year, day, root)
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module
