"""Typed, inspectable goal specifications for supported algebra problems."""

from dataclasses import dataclass
from typing import Protocol

from alphaalgebra.core.ast import Rational, Symbol
from alphaalgebra.core.proof_state import ProofState
from alphaalgebra.core.polynomial import polynomial_from_expr
from alphaalgebra.core.relations import Equation


class Goal(Protocol):
    """A mathematical objective that can be evaluated against a proof state."""

    def is_satisfied(self, state: ProofState) -> bool:
        """Return whether the state establishes this goal."""


@dataclass(frozen=True, slots=True)
class EquationSolutionGoal:
    """Goal asserting that one variable has one exact rational solution."""

    variable: str
    value: Rational

    def __post_init__(self) -> None:
        if not isinstance(self.variable, str) or not self.variable.strip():
            raise ValueError("variable must be a non-empty string")
        if not isinstance(self.value, Rational):
            raise TypeError("value must be a Rational expression")

    def is_satisfied(self, state: ProofState) -> bool:
        if not isinstance(state, ProofState) or len(state.relations) != 1:
            return False
        relation = state.relations[0]
        if not (
            isinstance(relation, Equation)
            and isinstance(relation.left, Symbol)
            and relation.left.name == self.variable
            and relation.right == self.value
        ):
            return False

        assumptions = state.assumptions
        value = self.value.value
        domain = assumptions.domain_of(self.variable)
        if assumptions.is_integer(self.variable) and value.denominator != 1:
            return False
        if domain is not None and domain.value == "natural" and value < 0:
            return False
        if assumptions.is_nonzero(self.variable) and value == 0:
            return False
        if assumptions.is_positive(self.variable) and value <= 0:
            return False
        return True


@dataclass(frozen=True, slots=True)
class PolynomialIdentityGoal:
    """Goal asserting that one polynomial equation is an identity."""

    def is_satisfied(self, state: ProofState) -> bool:
        if not isinstance(state, ProofState) or len(state.relations) != 1:
            return False
        relation = state.relations[0]
        if not isinstance(relation, Equation):
            return False
        try:
            return (
                polynomial_from_expr(relation.left)
                == polynomial_from_expr(relation.right)
            )
        except (TypeError, ValueError, AttributeError):
            return False
