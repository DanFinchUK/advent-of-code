"""Sparse systems of linear equations, solved exactly with Fractions.

Equations are added one at a time and the system is kept in reduced row
echelon form, so you can ask about a variable whenever you like. A variable
has a value once the equations pin it down, even if the variables around it
are still free.
"""

from collections import defaultdict
from collections.abc import Hashable, Mapping
from fractions import Fraction
from typing import Generic, TypeVar

K = TypeVar("K", bound=Hashable)


class InconsistentSystem(ValueError):
    pass


class LinearSystem(Generic[K]):
    def __init__(self) -> None:
        # pivot + sum(coefficient * variable) = constant, where every
        # variable in the row is free (never a pivot itself).
        self.pivots: dict[K, tuple[dict[K, Fraction], Fraction]] = {}
        # For each free variable, the pivots whose rows mention it.
        self.users: defaultdict[K, set[K]] = defaultdict(set)

    def add(
        self, coefficients: Mapping[K, int | Fraction], constant: int | Fraction
    ) -> None:
        """Add the equation sum(coefficient * variable) = constant."""
        row: dict[K, Fraction] = {}
        for variable, coefficient in coefficients.items():
            row[variable] = row.get(variable, Fraction(0)) + coefficient
        total = Fraction(constant)

        # Rewrite the equation in terms of free variables only.
        for variable in [v for v in row if v in self.pivots]:
            factor = row.pop(variable)
            pivot_row, pivot_constant = self.pivots[variable]
            for other, coefficient in pivot_row.items():
                row[other] = row.get(other, Fraction(0)) - factor * coefficient
            total -= factor * pivot_constant
        row = {v: c for v, c in row.items() if c != 0}

        if not row:
            if total != 0:
                raise InconsistentSystem(f"0 = {total}")
            return

        # Pivot on the variable that appears in the fewest rows, to keep the
        # rows sparse.
        pivot = min(row, key=lambda v: len(self.users.get(v, ())))
        scale = row.pop(pivot)
        row = {v: c / scale for v, c in row.items()}
        total /= scale

        # Eliminate the new pivot from every row that mentions it.
        for user in self.users.pop(pivot, set()):
            user_row, user_constant = self.pivots[user]
            factor = user_row.pop(pivot)
            for variable, coefficient in row.items():
                updated = user_row.get(variable, Fraction(0)) - factor * coefficient
                if updated:
                    user_row[variable] = updated
                    self.users[variable].add(user)
                else:
                    user_row.pop(variable, None)
                    self.users[variable].discard(user)
            self.pivots[user] = (user_row, user_constant - factor * total)

        self.pivots[pivot] = (row, total)
        for variable in row:
            self.users[variable].add(pivot)

    def value(self, variable: K) -> Fraction | None:
        """The variable's value, or None if the equations don't fix it."""
        entry = self.pivots.get(variable)
        if entry is None:
            return None
        row, constant = entry
        return None if row else constant
