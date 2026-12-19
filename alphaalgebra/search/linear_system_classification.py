"""Exact classification of two-variable affine-linear systems over Q.

This is a direct algebraic classifier, not a bounded proof search. It accepts
exactly two equations whose combined variable set contains exactly two names.
All arithmetic is performed with Fraction-backed polynomial coefficients.
Non-default assumptions are rejected because they can change the solution set.
"""
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction

from alphaalgebra.core.assumptions import Assumptions
from alphaalgebra.core.ast import Add, Expr, Multiply, Power, Symbol
from alphaalgebra.core.polynomial import Polynomial, polynomial_from_expr
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.relations import Equation


class LinearSystemKind(str, Enum):
    UNIQUE = "unique"
    INCONSISTENT = "inconsistent"
    INFINITE = "infinitely_many"


@dataclass(frozen=True, slots=True)
class LinearSystemClassification:
    """Classification over Q; solution is populated only for a unique system."""

    kind: LinearSystemKind
    variables: tuple[str, str]
    solution: tuple[Fraction, Fraction] | None = None

    @property
    def assignments(self) -> dict[str, Fraction] | None:
        """Return the unique assignment by variable name, otherwise None."""
        if self.solution is None:
            return None
        return dict(zip(self.variables, self.solution))


def _symbol_names(expression: Expr) -> set[str]:
    """Collect syntactically present symbols, including canceled variables."""
    if isinstance(expression, Symbol):
        return {expression.name}
    if isinstance(expression, (Add, Multiply)):
        children = expression.terms if isinstance(expression, Add) else expression.factors
        return set().union(*(_symbol_names(child) for child in children)) if children else set()
    if isinstance(expression, Power):
        return _symbol_names(expression.base) | _symbol_names(expression.exponent)
    return set()


def _residual_coefficients(relation: Equation) -> tuple[dict[str, Fraction], Fraction]:
    residual = (
        polynomial_from_expr(relation.left)
        + polynomial_from_expr(relation.right) * Polynomial.constant(-1)
    )
    coefficients: dict[str, Fraction] = {}
    constant = Fraction(0)
    for monomial, value in residual.terms:
        if not monomial:
            constant += value
        elif len(monomial) == 1 and monomial[0][1] == 1:
            name = monomial[0][0]
            coefficients[name] = coefficients.get(name, Fraction(0)) + value
        else:
            raise ValueError("classification supports affine-linear equations only")
    return coefficients, constant


def classify_linear_system(state: ProofState) -> LinearSystemClassification:
    """Classify a two-equation, two-variable affine-linear system over Q.

    The equations are normalized as a*x + b*y + c = 0. A nonzero determinant
    gives the unique solution by Cramer's rule. When it is zero, exact rank
    consistency checks distinguish an inconsistent pair from a dependent
    pair with infinitely many solutions.
    """
    if not isinstance(state, ProofState) or len(state.relations) != 2:
        raise ValueError("classification requires exactly two equations")
    if state.assumptions != Assumptions():
        raise ValueError("classification currently requires the unrestricted rational domain")
    if not all(isinstance(item, Equation) for item in state.relations):
        raise ValueError("classification supports equations only")

    rows = [_residual_coefficients(item) for item in state.relations]
    variables = tuple(sorted(set().union(*(
        _symbol_names(side)
        for relation in state.relations
        for side in (relation.left, relation.right)
    ))))
    if len(variables) != 2:
        raise ValueError("classification requires exactly two distinct variables")

    x, y = variables
    (first, c1), (second, c2) = rows
    a1, b1 = first.get(x, Fraction(0)), first.get(y, Fraction(0))
    a2, b2 = second.get(x, Fraction(0)), second.get(y, Fraction(0))
    determinant = a1 * b2 - a2 * b1

    if determinant:
        # a*x + b*y + c = 0
        x_value = (b1 * c2 - b2 * c1) / determinant
        y_value = (a2 * c1 - a1 * c2) / determinant
        return LinearSystemClassification(
            LinearSystemKind.UNIQUE, (x, y), (x_value, y_value)
        )

    coefficient_rank_zero = not any((a1, b1, a2, b2))
    if coefficient_rank_zero:
        kind = (
            LinearSystemKind.INFINITE
            if c1 == 0 and c2 == 0
            else LinearSystemKind.INCONSISTENT
        )
        return LinearSystemClassification(kind, (x, y))

    # With coefficient rank one, the augmented matrix has the same rank
    # exactly when both minors involving the constant column vanish.
    consistent = (a1 * c2 - a2 * c1 == 0) and (b1 * c2 - b2 * c1 == 0)
    kind = LinearSystemKind.INFINITE if consistent else LinearSystemKind.INCONSISTENT
    return LinearSystemClassification(kind, (x, y))
